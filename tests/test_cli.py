from typer.testing import CliRunner

from right_again.cli import app


def test_smoke(tmp_path, monkeypatch):
    monkeypatch.setenv("RIGHT_AGAIN_HOME", str(tmp_path / "local"))
    (tmp_path / "bound").mkdir()
    monkeypatch.chdir(tmp_path / "bound")
    cli = CliRunner()
    for args in (
        ["bind"],
        ["setup", "codex"],
        ["setup", "antigravity"],
        ["correct", "maps", "keep"],
        ["recall", "maps"],
    ):
        result = cli.invoke(app, args)
        assert not result.exit_code, result.output
    assert "abstained" in result.output
    assert not (tmp_path / "bound" / ".codex").exists()
