import json
from pathlib import Path

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

FASTA = ">GPR139\nMKTLLLLAVALAVAVLA"


async def _run_mcp_roundtrip() -> None:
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
            tool_names = {tool.name for tool in tools.tools}
            assert {
                "predict_single_pair",
                "screen_library",
                "predict_mutation_impact",
            }.issubset(tool_names)

            single = await session.call_tool(
                "predict_single_pair",
                {"smiles": "CCO", "fasta": FASTA},
            )
            assert single.isError is False
            payload = json.loads(single.content[0].text)
            assert payload["smiles"] == "CCO"


def test_mcp_roundtrip():
    anyio.run(_run_mcp_roundtrip)
