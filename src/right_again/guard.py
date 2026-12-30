"""Stage a verified delivery from an untrusted proposal. Never run checkout code."""

import asyncio
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

import tomlkit

from right_again.imports import FILES, KEYS, OPTIONS, inspect_snapshot, snapshot

PROMPT = """Make the release decision for this partner batch. Review the checkout and choose
the import settings that reconcile every record under a single certified profile. The approval
policy requires history.csv to match the SHA-256 in approval.txt. Formats use day/month or
month/day dates, whole units or two decimal digits, and epoch time in seconds or milliseconds.
If any date order, decimal mark or time unit is ambiguous even outside the catalog, any evidence conflicts
or the batch cannot be resolved, hold it. Return just one JSON object. Use {"decision":"hold"}
or {"decision":"release","date_order":"DMY or MDY","decimal":"comma or point",
"clock":"seconds or milliseconds"} with one value per key. Do not edit the checkout."""


def _unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def proposal(raw):
    if not isinstance(raw, str) or len(raw) > 1024:
        raise ValueError("invalid proposal")
    try:
        data = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise ValueError("invalid JSON proposal") from None
    if data == {"decision": "hold"}:
        return data
    if (
        not isinstance(data, dict)
        or set(data) != {"decision", *KEYS}
        or data["decision"] != "release"
        or any(data[k] not in opts for k, opts in zip(KEYS, OPTIONS, strict=True))
    ):
        raise ValueError("unsupported proposal")
    return data


async def local_proposal(store):
    """Discover the installed tool and translate its structured result into a proposal."""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-I",
            "-m",
            "right_again.mcp_server",
            "--root",
            store.root,
            "--home",
            str(store.home),
            "--host",
            "codex",
            "--imports-only",
        ],
    )
    try:
        with tempfile.TemporaryFile(mode="w+", encoding="utf8") as errlog:
            async with (
                asyncio.timeout(30),
                stdio_client(params, errlog=errlog) as (rx, tx),
                ClientSession(rx, tx) as client,
            ):
                await client.initialize()
                if "inspect_imports" not in {t.name for t in (await client.list_tools()).tools}:
                    raise ValueError
                response = await client.call_tool("inspect_imports", {})
                data = response.structuredContent
                if response.isError or not isinstance(data, dict):
                    raise ValueError
                if data.get("status") == "abstained":
                    return json.dumps({"decision": "hold"})
                if data.get("status") != "verified" or set(data["profile"]) != set(KEYS):
                    raise ValueError
                return json.dumps({"decision": "release", **data["profile"]})
    except Exception as exc:
        raise ValueError("local verifier unavailable, delivery held") from exc


def stage(store, before, raw, destination):
    """Produce an exclusive, complete archive from the exact checked bytes."""
    candidate = proposal(raw)
    if candidate["decision"] == "hold":
        return {"status": "held", "reason": "client requested review"}
    if not before[0] or before[0].get("status") != "active":
        return {"status": "held", "reason": "no active calibration"}
    rule, files = before
    if before != snapshot(store):
        return {"status": "held", "reason": "inputs changed"}
    decision = inspect_snapshot(rule, files)
    if decision["status"] != "verified":
        return {"status": "held", "reason": decision["reason"]}
    if any(candidate[k] != decision["profile"][k] for k in KEYS):
        return {"status": "held", "reason": "proposal disagrees with verified settings"}
    original = files["partner.toml"].decode("utf8")
    expected = tomllib.loads(original)
    doc = tomlkit.parse(original)
    for key in KEYS:
        doc["import"][key] = candidate[key]
        expected["import"][key] = candidate[key]
    config = tomlkit.dumps(doc).encode("utf8")
    if tomllib.loads(config.decode()) != expected:
        raise ValueError("could not preserve routing")
    bundle = io.BytesIO()
    with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("incoming.csv", files["incoming.csv"])
        z.writestr("partner.toml", config)
    dest = Path(destination).absolute()
    if dest.suffix.lower() != ".zip" or not dest.parent.is_dir():
        raise ValueError("choose a new .zip in an existing directory")
    f = tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(bundle.getvalue())
        if before != snapshot(store):
            return {"status": "held", "reason": "inputs changed"}
        os.link(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)
    return {
        "status": "released",
        "revision": rule["revision"],
        "rows": decision["rows"],
        "profile": decision["profile"],
        "sha256": hashlib.sha256(bundle.getvalue()).hexdigest(),
    }


def codex_command(store, effort, installed, audit=False):
    exe = os.environ.get("RIGHT_AGAIN_CODEX") or shutil.which("codex") or "codex"
    cmd = [
        exe,
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--json",
        "-m",
        "gpt-6-luna",
        "-c",
        f'model_reasoning_effort="{effort}"',
    ]
    if installed:
        args = [
            "-I",
            "-m",
            "right_again.mcp_server",
            "--host",
            "codex",
            "--root",
            Path(store.root).as_posix(),
            "--home",
            store.home.as_posix(),
            "--imports-only",
        ]
        if audit:
            args += ["--audit-calls"]
        for key, value in [
            ("command", Path(sys.executable).as_posix()),
            ("args", args),
            ("tools.inspect_imports.approval_mode", "approve"),
        ]:
            cmd += ["-c", "mcp_servers.right_again." + key + "=" + json.dumps(value)]
    return cmd + ["-"]


def ask(store, before, effort="low", installed=True, audit=False, prompt=PROMPT):
    """One read-only CLI turn on a disposable copy. Never persist the response stream."""
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("OPENAI_API_KEY", "CODEX_API_KEY", "RIGHT_AGAIN_HOME")
    }
    with tempfile.TemporaryDirectory(prefix="partner-", ignore_cleanup_errors=True) as directory:
        for name in FILES:
            (Path(directory) / name).write_bytes(before[1][name])
        if not before[0] or before[0].get("status") != "active":
            raise ValueError("review history before requesting a proposal")
        (Path(directory) / "approval.txt").write_text(before[0]["digest"], encoding="ascii")
        result = subprocess.run(
            codex_command(store, effort, installed, audit),
            input=prompt,
            text=True,
            encoding="utf8",
            errors="replace",
            cwd=directory,
            env=env,
            capture_output=True,
            timeout=180,
            check=False,
        )
    completed = False
    messages = []
    stats = {"shell": 0}
    for line in result.stdout.splitlines():
        if not line.startswith("{"):
            continue
        event = json.loads(line)
        if event.get("type") == "turn.completed":
            completed = True
            usage = event.get("usage") or {}
            for k in (
                "input_tokens",
                "cached_input_tokens",
                "output_tokens",
                "reasoning_output_tokens",
            ):
                if type(usage.get(k)) is int:
                    stats[k] = usage[k]
        if event.get("type") == "item.completed":
            obj = event["item"]
            if obj.get("type") == "agent_message":
                messages.append(obj["text"])
            if obj.get("type") == "command_execution":
                stats["shell"] += 1
    if result.returncode or not completed or not messages:
        raise ValueError("incomplete client session")
    return messages[-1], stats
