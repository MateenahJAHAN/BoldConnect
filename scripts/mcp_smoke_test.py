from __future__ import annotations

from pathlib import Path

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

FASTA = ">GPR139\nMKTLLLLAVALAVAVLA"


async def run() -> None:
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
            tool_names = [tool.name for tool in tools.tools]
            print("TOOLS", tool_names)

            single = await session.call_tool(
                "predict_single_pair",
                {"smiles": "CCO", "fasta": FASTA},
            )
            print("predict_single_pair", single.content)

            library = await session.call_tool(
                "screen_library",
                {"fasta": FASTA, "top_k": 3},
            )
            print("screen_library", library.content)

            mutation = await session.call_tool(
                "predict_mutation_impact",
                {
                    "smiles": "CCO",
                    "wild_type_fasta": FASTA,
                    "mutation_pos": 3,
                    "new_aa": "A",
                },
            )
            print("predict_mutation_impact", mutation.content)


if __name__ == "__main__":
    anyio.run(run)
