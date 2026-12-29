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


def test_teach_positional_arguments(tmp_path, monkeypatch):
    monkeypatch.setenv("RIGHT_AGAIN_HOME", str(tmp_path / "local"))
    (tmp_path / "root").mkdir()
    monkeypatch.chdir(tmp_path / "root")
    cli = CliRunner()
    assert cli.invoke(app, ["bind"]).exit_code == 0
    for args, status in [
        (["maps", "project", "30", "30"], "pending"),
        (["maps", "project", "73", "19"], "active"),
        (["photos", "decode", "6"], "active"),
        (["reports", "count"], "active"),
    ]:
        result = cli.invoke(app, ["teach", *args])
        assert result.exit_code == 0 and status in result.output, result.output
