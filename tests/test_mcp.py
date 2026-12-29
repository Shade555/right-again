import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from right_again.storage import Store


def test_restart_across_two_stdio_servers(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    state = tmp_path / "db"
    store = Store(root, state)
    store.bind("beta")

    async def invoke(host, tool, args):
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "right_again.mcp_server", "--root", str(root), "--host", host],
            env={"RIGHT_AGAIN_HOME": str(state)},
        )
        async with stdio_client(params) as (rx, tx), ClientSession(rx, tx) as session:
            await session.initialize()
            assert len((await session.list_tools()).tools) == 6
            res = await session.call_tool(tool, args)
            assert not res.isError, res.content
            return res.structuredContent

    learned = asyncio.run(
        invoke(
            "codex",
            "evaluate_check",
            dict(case_id="maps", operation="project", input=[7, 18], request_id="train"),
        )
    )
    assert learned["status"] == "active"
    recall = asyncio.run(
        invoke(
            "antigravity",
            "recall_lesson",
            dict(interface="projected_pin", intent="longitude_first", request_id="r" * 64),
        )
    )
    assert recall["action"] == "swap"
    assert recall["run_id"] == "decision-" + "r" * 64
    outcome = asyncio.run(
        invoke(
            "antigravity",
            "report_outcome",
            {"run_id": recall["run_id"], "artifact_ref": "swap", "request_id": "outcome"},
        )
    )
    assert outcome["verdict"] == "pass"
