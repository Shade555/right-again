import asyncio
import json
import runpy
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from right_again.guard import codex_command, stage
from right_again.imports import SCOPE, calibrate, snapshot
from right_again.storage import Store

study = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmark/delivery.py"))


def make(tmp, scene):
    root = tmp / "source"
    root.mkdir()
    files, update = study["fixture"]("practice", scene)
    for k, v in files.items():
        (root / k).write_bytes(v)
    store = Store(root, tmp / "state")
    store.bind("unknown")
    assert calibrate(store)["status"] == "active"
    (root / "history.csv").write_bytes(update)
    return store


@pytest.mark.parametrize("scene", study["SCENES"])
def test_all_release_proposals(tmp_path, scene):
    store = make(tmp_path, scene)
    before = snapshot(store)
    for i, values in enumerate(study["FORMATS"]):
        settings = dict(zip(study["KEYS"], values, strict=True))
        dest = tmp_path / f"{i}.zip"
        result = stage(store, before, json.dumps(dict(decision="release", **settings)), dest)
        if i == study["expected"](scene):
            assert result["status"] == "released"
            assert study["package_code"](dest, before) == i
        else:
            assert result["status"] == "held" and not dest.exists()
        assert snapshot(store) == before


def test_audited_mcp(tmp_path):
    store = make(tmp_path, "refund")
    cmd = codex_command(store, "low", True, True)
    args = json.loads(
        next(x.split("=", 1)[1] for x in cmd if x.startswith("mcp_servers.right_again.args="))
    )

    async def check():
        params = StdioServerParameters(command=sys.executable, args=args)
        async with stdio_client(params) as (rx, tx), ClientSession(rx, tx) as session:
            await session.initialize()
            assert [t.name for t in (await session.list_tools()).tools] == ["inspect_imports"]
            result = await session.call_tool("inspect_imports", {})
            assert result.structuredContent["status"] == "verified"

    asyncio.run(check())
    assert len(store.history("mcp-start", SCOPE)) == 1
    assert len(store.history("mcp-call", SCOPE)) == 1
