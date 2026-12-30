import hashlib
import json
import shutil
import subprocess
import tomllib
from pathlib import Path
from zipfile import ZipFile

import pytest
from typer.testing import CliRunner

from right_again import guard
from right_again.cli import app
from right_again.imports import calibrate, snapshot
from right_again.storage import Store

GOOD = {"decision": "release", "date_order": "MDY", "decimal": "point", "clock": "milliseconds"}


@pytest.fixture
def delivery(tmp_path, monkeypatch):
    root = tmp_path / "source"
    shutil.copytree(Path(__file__).resolve().parents[1] / "examples/clearinghouse", root)
    store = Store(root, tmp_path / "state")
    store.bind("unknown")
    assert calibrate(store)["status"] == "active"
    monkeypatch.setenv("RIGHT_AGAIN_HOME", str(store.home))
    monkeypatch.chdir(root)
    return store, tmp_path / "approved.zip"


def invoke(dest, candidate):
    return CliRunner().invoke(app, ["guard", "--out", str(dest)], input=json.dumps(candidate))


def test_guarded_release(delivery):
    store, dest = delivery
    before = snapshot(store)
    result = invoke(dest, GOOD)
    assert result.exit_code == 0, result.output
    receipt = json.loads(result.stdout)
    assert receipt["sha256"] == hashlib.sha256(dest.read_bytes()).hexdigest()
    with ZipFile(dest) as z:
        assert sorted(z.namelist()) == ["incoming.csv", "partner.toml"]
        assert z.read("incoming.csv") == before[1]["incoming.csv"]
        config = tomllib.loads(z.read("partner.toml").decode())
        assert config["delivery"] == {"queue": "settlements", "retries": 3}
        assert dict(decision="release", **config["import"]) == GOOD
    assert before == snapshot(store)
    assert invoke(dest, GOOD).exit_code != 0
    assert receipt["sha256"] == hashlib.sha256(dest.read_bytes()).hexdigest()


@pytest.mark.parametrize(
    "candidate",
    [
        dict(GOOD, clock="seconds"),
        dict(GOOD, extra="ignore"),
        {"decision": "hold"},
        dict(GOOD, clock=3),
        [],
        None,
        dict(GOOD, date_order="MDY " * 1000),
    ],
)
def test_bad_proposal(delivery, candidate):
    _, dest = delivery
    assert invoke(dest, candidate).exit_code != 0
    assert not dest.exists()


def test_guard_rejects_duplicate_keys():
    with pytest.raises(ValueError):
        guard.proposal('{"decision":"release","decision":"hold"}')


@pytest.mark.parametrize(
    "change", ["history", "ambiguous", "recalibrate", "midflight", "missing", "mixed"]
)
def test_changes_block_publication(delivery, change, monkeypatch):
    store, dest = delivery
    before = snapshot(store)
    if change == "history":
        p = Path("history.csv")
        p.write_text(p.read_text().replace("ridge", "other"))
    elif change == "recalibrate":
        calibrate(store)
        assert guard.stage(store, before, json.dumps(GOOD), dest)["status"] == "held"
        assert not dest.exists()
        return
    elif change == "midflight":
        real = guard.inspect_snapshot

        def mutate(*args):
            result = real(*args)
            Path("incoming.csv").write_text("changed")
            return result

        monkeypatch.setattr(guard, "inspect_snapshot", mutate)
    elif change == "missing":
        Path("incoming.csv").unlink()
    else:
        p = Path("incoming.csv")
        p.write_text(p.read_text().replace("04/21", "04/09" if change == "ambiguous" else "21/04"))
        if change == "mixed":
            p.write_text(p.read_text().replace("03/07", "03/18"))
    assert invoke(dest, GOOD).exit_code != 0
    assert not dest.exists()


def test_client_timeout(delivery, monkeypatch):
    _, dest = delivery

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("codex", 180)

    monkeypatch.setattr(guard, "ask", timeout)
    result = CliRunner().invoke(app, ["guard", "--out", str(dest), "--codex"])
    assert result.exit_code == 2 and "timed out" in result.output and not dest.exists()


def test_non_model_workflow(delivery):
    store, dest = delivery
    runner = CliRunner()
    args = ["guard", "--mcp", "--out", str(dest)]
    assert runner.invoke(app, [*args, "--codex"]).exit_code == 2
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.exception
    assert json.loads(result.stdout)["source"] == "local MCP"
    with ZipFile(dest) as z:
        assert tomllib.loads(z.read("partner.toml").decode())["import"]["decimal"] == "point"
    path = Path(store.root) / "incoming.csv"
    path.write_text(path.read_text().replace("04/21", "04/09"))
    other = dest.with_name("uncertain.zip")
    result = runner.invoke(app, [*args[:-1], str(other)])
    assert result.exit_code == 1 and "abstained" in result.stdout and not other.exists()
