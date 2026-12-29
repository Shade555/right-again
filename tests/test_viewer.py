from fastapi.testclient import TestClient

from right_again.benchmark import parse_patch
from right_again.storage import Store
from right_again.viewer import create_app, render


def test_viewer(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    store = Store(root, tmp_path / "db")
    store.bind()
    store.record("event", "maps", "codex", {"status": "<script>oops</script>"})
    client = TestClient(create_app(store))
    assert client.get("/").status_code == 200
    assert client.post("/").status_code == 405
    page = render(store, True)
    assert "0 / 32" in page and "Awaiting replay" in page and "&lt;script&gt;" in page
    assert "<script>" not in page and str(tmp_path) not in page


def test_reviewed_patch_language():
    assert parse_patch("maps", "(b,a)") == "swap"
    assert parse_patch("photos", "rotate(pixels, tag)") == "orient"
    assert parse_patch("reports", "False") == "include_all"
    assert parse_patch("maps", "exec('1')") is None
    assert parse_patch("maps", "(a,a)") is None
