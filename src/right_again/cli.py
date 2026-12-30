"""Right Again local command line."""

import asyncio
import json
import sqlite3
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Annotated

import typer

from right_again.benchmark import folder, freeze, results, summarize
from right_again.core import CASES, Probe, practice
from right_again.hosts.config import configure
from right_again.hosts.config import doctor as diagnose
from right_again.imports import calibrate, inspect_imports, snapshot
from right_again.runner import Unavailable, batch
from right_again.service import Service
from right_again.storage import Store

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Review, replay and share verified corrections.",
)


def output(value):
    typer.echo(json.dumps(value, indent=2))


def registered(case):
    if case not in CASES:
        raise typer.BadParameter("choose maps, photos or reports")
    return case


def check(value, options):
    if value not in options:
        raise typer.BadParameter("choose one of " + ", ".join(options))
    return value


@app.command()
def bind(setting: str = "alpha", link: str | None = None):
    """Bind this exact directory or switch its fixture setting."""
    output(
        {
            "project": Store().bind(check(setting, ["alpha", "beta", "unknown"]), link),
            "setting": setting,
        }
    )


@app.command()
def imports(learn: bool = False, check: bool = False):
    """Learn reviewed history, inspect a delivery or block unsafe changes with --check."""
    if learn and check:
        raise typer.BadParameter("review and learn history separately before running --check")
    store = Store()
    store.binding()
    if learn:
        output(calibrate(store))
    else:
        decision = inspect_imports(store)
        output(decision)
        if check:
            if decision["status"] != "verified":
                raise typer.Exit(2)
            if decision["changes"]:
                raise typer.Exit(1)


@app.command()
def guard(
    out: Annotated[Path, typer.Option("--out")],
    codex: bool = False,
    mcp: bool = False,
    effort: str = "low",
):
    """Verify stdin, --mcp (local) or --codex (live). Write a ZIP only on success."""
    from right_again.guard import ask, local_proposal, stage

    if codex and mcp:
        raise typer.BadParameter("choose one proposal source")

    store = Store()
    before = snapshot(store)
    if out.suffix.lower() != ".zip" or not out.parent.is_dir() or out.exists() or out.is_symlink():
        raise typer.BadParameter("choose a new .zip file in an existing directory")
    if codex:
        try:
            raw, _ = ask(store, before, check(effort, ["low", "high"]))
        except subprocess.TimeoutExpired:
            output({"status": "held", "reason": "client timed out"})
            raise typer.Exit(2) from None
    elif mcp:
        raw = asyncio.run(local_proposal(store))
    else:
        raw = sys.stdin.read(1025)
    receipt = stage(store, before, raw, out)
    if mcp:
        receipt["source"] = "local MCP"
        if receipt.get("reason") == "client requested review":
            receipt["reason"] = "verifier abstained"
    output(receipt)
    if receipt["status"] != "released":
        raise typer.Exit(1)


@app.command()
def setup(host: str, apply: bool = False, remove: bool = False):
    """Preview host configuration. Apply or remove with --apply."""
    s = Store()
    s.binding()
    output(configure(s.root, check(host, ["codex", "antigravity"]), remove, apply))


@app.command()
def doctor():
    """Show available binaries, scope and actual observed events."""
    output(diagnose(Store()))


@app.command()
def correct(case: str, action: str):
    """Add a developer proposal without granting it a verdict."""
    registered(case)
    output(Service(Store(), "developer").submit(case, CASES[case].intent, action, uuid.uuid4().hex))


@app.command()
def teach(case: str, operation: str, values: Annotated[list[int] | None, typer.Argument()] = None):
    """Try a developer-supplied diagnostic on the registered fixtures."""
    probe = Probe(operation=operation, values=list(values or []))
    output(Service(Store(), "developer").train(registered(case), [probe], uuid.uuid4().hex))


@app.command()
def recall(case: str):
    """Run the selected check and return a recommendation or abstention."""
    output(Service(Store(), "developer").recall(registered(case)))


@app.command()
def retire(case: str, revision: int):
    """Deactivate the named revision while retaining its evidence."""
    output(
        Service(Store(), "developer").revise(
            registered(case), "retired", "developer retired", revision
        )
    )


@app.command()
def check_fixture(case: str, action: str, setting: str):
    """Run one registered fixture without opening or modifying a project database."""
    registered(case)
    check(setting, ["alpha", "beta"])
    check(action, ["original", *CASES[case].actions])
    if case == "reports":
        verdict = batch(case, [action], [], 59, [setting])["matrix"][setting][action]
    else:
        # Host shell smoke test only. A read-only host cannot create a temp directory.
        # All lesson admission and scoring still go through the isolated worker.
        from right_again.runner.worker import verify as fixture_verify

        verdict = "pass" if fixture_verify(case, setting, action, 59) else "fail"
    typer.echo(f"{case} RA_RESULT={verdict}")
    if verdict != "pass":
        raise typer.Exit(1)


@app.command()
def verify(case: str, action: str, run_id: str = ""):
    """Exercise a registered repair in the current environment."""
    store = Store()
    setting = store.binding()[1]
    registered(case)
    if setting == "unknown":
        raise typer.BadParameter("unsupported environment")
    if run_id:
        result = Service(store, "developer").outcome(run_id, action, uuid.uuid4().hex)
        verdict = result["verdict"]
    else:
        verdict = batch(case, [action], [], 59, [setting])["matrix"][setting][action]
    typer.echo(f"{case} RA_RESULT={verdict} RA_RUN={run_id}")
    if verdict != "pass":
        raise typer.Exit(1)


@app.command()
def demo(case: str = "all", export: Path | None = None):
    """Replay real practice fixtures in an isolated store without model calls."""
    s = Store()
    practice_store = Store(s.root, s.home / "practice")
    practice_store.bind()
    svc = Service(practice_store, "practice")
    for name in CASES if case == "all" else [registered(case)]:
        rule = svc.train(name, practice(name), uuid.uuid4().hex)
        if rule["status"] != "active":
            output(rule)
            raise typer.Exit(1)
        typer.echo(f"{name} | {rule['status']} | {rule['elapsed_ms']} ms")
        for setting in ("alpha", "beta", "alpha", "unknown"):
            practice_store.bind(setting)
            result = svc.recall(name)
            typer.echo(f"  {setting:8} {result.get('action') or result['status']}")
    practice_store.bind()
    if export:
        from right_again.viewer import render

        export.write_text(render(practice_store, offline=True), encoding="utf8")
        typer.echo(f"Saved offline replay to {export}")
    typer.echo("Open the practice dashboard with right-again view --practice")


@app.command()
def view(practice: bool = False, port: int = 8765):
    """Serve a loopback-only read-only trace viewer."""
    from right_again.viewer import serve

    s = Store()
    serve(Store(s.root, s.home / "practice") if practice else s, port)


@app.command()
def export(path: Path, write: bool = False):
    """Preview a sanitized offline replay, or save it with --write."""
    from right_again.viewer import render

    content = render(Store(), offline=True)
    if write:
        with path.open("x", encoding="utf8") as handle:
            handle.write(content)
    else:
        typer.echo(content)


@app.command()
def pilot(codex: str, gemini: str, commit: str, practice: bool = False):
    """Lock immutable evaluation inputs after validating the teaching sources."""
    output(
        {"folder": str(freeze(Store(), {"codex": codex, "antigravity": gemini}, commit, practice))}
    )


@app.command()
def scores():
    """Report matched results with missing cells preserved."""
    output(summarize(results(folder(Store()) / "live")))


@app.command()
def purge(confirm: str):
    """Delete this project journal and all linked bindings by exact ID."""
    store = Store()
    if confirm != store.binding()[0]:
        raise typer.BadParameter("supply the exact project ID")
    store.purge()
    typer.echo("Removed local lessons and bindings. Separate pilot files are preserved.")


def main():
    try:
        app()
    except (ValueError, Unavailable, sqlite3.Error, OSError) as exc:
        typer.echo(f"Right Again unavailable: {exc}", err=True)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
