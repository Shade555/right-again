import json

import pytest

from right_again.core import practice
from right_again.hosts import capture
from right_again.hosts.config import configure
from right_again.service import Service
from right_again.storage import Store


@pytest.fixture
def store(tmp_path):
    root = tmp_path / "client"
    root.mkdir()
    s = Store(root, tmp_path / "state")
    s.bind()
    return s


def test_restart_isolation_and_revoke(store, tmp_path):
    project = store.binding()[0]
    s = Service(store, "codex")
    assert s.recall("maps")["status"] == "abstained"
    rule = s.train("maps", practice("maps"), "teach")
    assert rule == s.train("maps", [], "teach")
    fresh = Store(store.root, store.home)
    assert fresh.head("maps") == rule
    other = tmp_path / "other"
    other.mkdir()
    new = Store(other, store.home)
    new.bind()
    assert new.head("maps") is None
    new.purge()
    new.bind("beta", project)
    receiver = Service(new, "antigravity")
    attempt = receiver.recall("maps")
    assert attempt["action"] == "swap"
    assert receiver.outcome(attempt["run_id"], "swap", "result")["verdict"] == "pass"
    new.bind("unknown")
    assert receiver.recall("maps")["status"] == "abstained"
    s.revise("maps", "retired", "developer retired", 1)
    assert s.recall("maps")["reason"] == "retired"
    with pytest.raises(ValueError):
        s.revise("maps", "retired", "duplicate", 1)
    assert len(store.history("lesson")) == 2


@pytest.mark.parametrize("host", ["codex", "antigravity"])
@pytest.mark.parametrize(
    "message,expected",
    [
        ("1 passed", "pass"),
        ("AssertionError", "assertion failure"),
        ("KeyboardInterrupt", "interrupted"),
        ("ImportError", "missing dependency"),
    ],
)
def test_capture(store, host, message, expected):
    message += " secret_token=private"
    args = {"command": "pytest maps"}
    event = {
        "tool_use_id": "c",
        "session_id": "s",
        "tool_name": "Bash",
        "tool_input": args,
        "tool_response": message,
        "toolCall": {"id": "d", "name": "run_command", "args": args},
        "result": message,
    }
    assert capture(store, host, event)["status"] == expected
    capture(store, host, event)
    assert len(store.history()) == 1
    assert "secret_token" not in json.dumps(store.history())
    assert store.head("maps") is None


@pytest.mark.parametrize("host", ["codex", "antigravity"])
def test_setup_removal(store, host):
    from pathlib import Path

    root = Path(store.root)
    config = root / (".codex" if host == "codex" else ".agents") / "hooks.json"
    configure(root, host)
    assert not config.exists()
    config.parent.mkdir()
    config.write_text('{"existing": 1}')
    for _ in range(2):
        configure(root, host, apply=True)
    assert config.read_text().count("right-again-hook") == 1
    if host == "antigravity":
        assert (
            "right_again"
            in json.loads((config.parent / "mcp_config.json").read_text())["mcpServers"]
        )
    configure(root, host, apply=True, remove=True)
    assert "right-again-hook" not in config.read_text()
    assert json.loads(config.read_text())["existing"] == 1


def test_invalid_contract_and_duplicate_proposals(store):
    s = Service(store, "developer")
    with pytest.raises(ValueError):
        s.submit("maps", "contradiction", "swap", "key")
    a = s.submit("maps", "longitude_first", "swap", "key")
    assert s.submit("maps", "longitude_first", "keep", "key") == a
    assert store.head("maps") is None


def test_contradiction(store, monkeypatch):
    service = Service(store, "practice")
    store.record(
        "lesson",
        "maps",
        "practice",
        {"status": "active", "mapping": {"common": "keep"}, "version": "1", "probe": None},
        expected=0,
    )
    run = service.recall("maps")
    monkeypatch.setattr(
        "right_again.service.batch", lambda *a: {"matrix": {"alpha": {"keep": "fail"}}}
    )
    assert service.outcome(run["run_id"], "keep", "result")["verdict"] == "fail"
    assert store.head("maps")["status"] == "suspended"


def test_request_ids_cannot_cross_task_client_or_operation(store):
    s = Service(store, "codex")
    first = s.recall("maps", "decision-a")
    assert first == s.recall("maps", "decision-a")
    with pytest.raises(ValueError, match="already used"):
        s.recall("photos", "decision-a")
    with pytest.raises(ValueError, match="already used"):
        Service(store, "antigravity").recall("maps", "decision-a")
    with pytest.raises(ValueError, match="already used"):
        s.submit("maps", "longitude_first", "keep", "decision-a")
    assert len(store.history()) == 1


def test_recall_cannot_outlive_contract(store, monkeypatch):
    s = Service(store, "codex")
    store.record(
        "lesson",
        "maps",
        "codex",
        {"status": "active", "mapping": {"common": "keep"}, "version": "1", "probe": None},
        expected=0,
    )
    decision = s.recall("maps", "first")
    assert decision["action"] == "keep"
    store.bind("beta")
    with pytest.raises(ValueError, match="stale decision"):
        s.recall("maps", "first")
    store.bind("alpha")

    def change_during_probe(*_):
        s.revise("maps", "retired", "developer retired", 1)
        return "common"

    monkeypatch.setattr("right_again.service.observe", change_during_probe)
    with pytest.raises(ValueError, match="changed during recall"):
        s.recall("maps", "second")
    assert store.lookup("second") is None
    with pytest.raises(ValueError, match="stale decision"):
        s.recall("maps", "first")


def test_outcome_retry_is_bound_to_one_patch(store, monkeypatch):
    s = Service(store, "codex")
    store.record(
        "lesson",
        "maps",
        "codex",
        {"status": "active", "mapping": {"common": "keep"}, "version": "1", "probe": None},
        expected=0,
    )
    s.recall("maps", "r1")
    s.recall("maps", "r2")
    monkeypatch.setattr(
        "right_again.service.batch", lambda *args: {"matrix": {"alpha": {"keep": "pass"}}}
    )
    r = s.outcome("r1", "keep", "o")
    assert s.outcome("r1", "keep", "o") == r
    with pytest.raises(ValueError, match="another patch"):
        s.outcome("r2", "keep", "o")
    with pytest.raises(ValueError, match="another patch"):
        s.outcome("r1", "swap", "o")
