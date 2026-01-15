from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

try:
    from anthropic import Anthropic
except ImportError:  # pragma: no cover - optional dependency
    print("Anthropic SDK not installed. Run: python3 -m pip install -r requirements-dev.txt")
    sys.exit(1)

FASTA = ">GPR139\nMKTLLLLAVALAVAVLA"


def _require_api_key() -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Missing ANTHROPIC_API_KEY environment variable.")
        sys.exit(1)
    return api_key


def _convert_tools(tools) -> list[dict[str, object]]:
    converted = []
    for tool in tools.tools:
        input_schema = tool.inputSchema or {"type": "object", "properties": {}}
        converted.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": input_schema,
            }
        )
    return converted


async def _call_tool(session: ClientSession, name: str, arguments: dict) -> str:
    result = await session.call_tool(name, arguments)
    if result.isError:
        return json.dumps({"error": "tool_failed", "name": name})
    texts = []
    for item in result.content:
        text = getattr(item, "text", "")
        if text:
            texts.append(text)
    return "\n".join(texts) or json.dumps({"status": "no_content"})


async def run() -> None:
    api_key = _require_api_key()
    client = Anthropic(api_key=api_key)
    repo_root = Path(__file__).resolve().parents[1]

    params = StdioServerParameters(
        command="python3",
        args=["-m", "synapse_mcp.server"],
        cwd=str(repo_root),
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            anthropic_tools = _convert_tools(tools)

            messages = [
                {
                    "role": "user",
                    "content": (
                        "Use screen_library to rank ligands for this receptor sequence. "
                        "Return a short summary of the top 3 hits.\n\n"
                        f"{FASTA}"
                    ),
                }
            ]

            for _ in range(3):
                response = client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=300,
                    temperature=0.2,
                    tools=anthropic_tools,
                    messages=messages,
                )

                if response.stop_reason != "tool_use":
                    text_blocks = [
                        block.text for block in response.content if block.type == "text"
                    ]
                    print("\n".join(text_blocks))
                    return

                tool_results = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    tool_output = await _call_tool(session, block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": tool_output,
                        }
                    )

                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})

    print("No final response produced.")
    sys.exit(1)


if __name__ == "__main__":
    anyio.run(run)
