import asyncio
import json
import runpy
import shutil
from pathlib import Path

import pytest

from right_again import imports
from right_again.mcp_server import server
from right_again.storage import Store

BASE = Path(__file__).resolve().parents[1]
study = runpy.run_path(str(BASE / "benchmark/field_study.py"))


@pytest.fixture
def shop(tmp_path):
    root = tmp_path / "shop"
    shutil.copytree(BASE / "examples/clearinghouse", root)
    store = Store(root, tmp_path / "state")
    store.bind("unknown")
    assert imports.inspect_imports(store)["status"] == "abstained"
    assert imports.calibrate(store)["status"] == "active"
    return store


def test_read_only_tool(shop):
    mcp = server(shop, "codex", True)
    assert [t.name for t in asyncio.run(mcp.list_tools())] == ["inspect_imports"]
    before = shop.history()
    result = asyncio.run(mcp.call_tool("inspect_imports", {}))[1]
    assert result["changes"] == {"date_order": "MDY", "decimal": "point", "clock": "milliseconds"}
    assert shop.history() == before
    assert "1704067200" not in json.dumps(before)
    path = Path(shop.root) / "history.csv"
    path.write_text(path.read_text().replace("-83,", "-82,"))
    assert imports.inspect_imports(shop)["status"] == "abstained"
    assert imports.calibrate(shop)["status"] == "suspended"
    assert imports.inspect_imports(shop)["status"] == "abstained"


@pytest.mark.parametrize(
    "body",
    [
        "",
        "1" * 65537,
        "wrong,header\n",
        "posted,amount,received\n03/07/2025,4,1741382400999\n04/09/2025,7,1745193600012\n",
        "posted,amount,received\n03/07/2025,4,1741382400\n04/21/2025,7.32,1745193600\n",
        "posted,amount,received\n04/21/2025,7.32,1745193600012\n" * 1,
    ],
)
def test_refuse_weak_or_unseen(shop, body):
    (Path(shop.root) / "incoming.csv").write_text(body)
    assert imports.inspect_imports(shop)["status"] == "abstained"


def test_no_unstable_recall(shop, monkeypatch):
    original = imports.read
    seen = set()

    def change(root, name):
        if name in seen:
            return b"drift"
        seen.add(name)
        return original(root, name)

    monkeypatch.setattr(imports, "read", change)
    assert imports.inspect_imports(shop)["status"] == "abstained"


@pytest.mark.parametrize("case", study["CASES"])
def test_practice_grader(tmp_path, case):
    root = tmp_path / "checkout"
    root.mkdir()
    files, hidden = study["task"]("practice only", case)
    for name, data in files.items():
        (root / name).write_bytes(data)
    store = Store(root, tmp_path / "state")
    store.bind("unknown")
    assert imports.calibrate(store)["status"] == "active"
    result = imports.inspect_imports(store)
    if hidden:
        assert study["grade"](root, files, hidden)[0] == "incorrect"
        (root / "partner.toml").write_bytes(study["config"](tuple(result["profile"].values())))
        assert imports.inspect_imports(store)["changes"] == {}
    else:
        assert result["status"] == "abstained"
    assert study["grade"](root, files, hidden)[0] == "pass"
    (root / "extra.py").write_text("print(1)")
    assert study["grade"](root, files, hidden)[0] == "scope"


def test_no_prompt_hint_or_private_payload():
    assert len(set(study["SLOTS"])) == 16
    assert "right_again" not in study["PROMPT"].lower()
    record = {
        "type": "item.completed",
        "item": {
            "type": "mcp_tool_call",
            "server": "right_again",
            "tool": "inspect_imports",
            "result": {"structured_content": {"status": "abstained", "note": "secret"}},
        },
    }
    metrics = study["metrics"](json.dumps(record))
    assert metrics["calls"] == metrics["abstained"] == 1
    assert "secret" not in json.dumps(metrics)
