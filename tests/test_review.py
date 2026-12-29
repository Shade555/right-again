from right_again.core import VERSION
from right_again.service import Service
from right_again.storage import Store


def test_invalid_candidates_do_not_replace_verified_rule(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    store = Store(root, tmp_path / "db")
    store.bind()
    developer = Service(store, "developer")
    store.record(
        "lesson",
        "maps",
        "codex",
        {"status": "active", "version": VERSION, "probe": None, "mapping": {"common": "keep"}},
        expected=0,
    )
    store.record("lesson", "maps", "codex", {"status": "pending", "version": VERSION}, expected=1)
    assert store.head("maps")["revision"] == 1
    developer.submit("maps", "longitude_first", "swap", "note-1")
    assert store.head("maps")["revision"] == 3
    assert developer.recall("maps")["reason"] == "suspended"
    assert Service(store, "codex").train("maps", [], "blocked")["status"] == "pending"
    assert store.head("maps")["status"] == "suspended"


def test_unsupported_abi_abstains_without_probe(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    store = Store(root, tmp_path / "db")
    store.bind()
    store.record("lesson", "maps", "codex", {"status": "active", "version": "old"}, expected=0)
    result = Service(store, "developer").recall("maps")
    assert result["reason"] == "unsupported contract"
