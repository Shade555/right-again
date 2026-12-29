"""Previewable host registrations. Preserve unrelated user settings."""

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import tomlkit

from right_again import __version__


def binary(name):
    return str(Path(sys.executable).with_name(name + (".exe" if os.name == "nt" else "")))


def command(parts):
    return subprocess.list2cmdline(parts) if os.name == "nt" else shlex.join(parts)


def agy():
    path = Path(sys.prefix).parent / ".private" / "tools" / "agy.exe"
    return shutil.which("agy") or (str(path) if path.exists() else None)


def configure(root, host, remove=False, apply=False):
    root = Path(root).resolve()
    folder = root / (".codex" if host == "codex" else ".agents")
    hook = folder / "hooks.json"
    if folder.is_symlink() or hook.is_symlink() or folder.resolve().parent != root:
        raise ValueError("unsafe config path")
    config = json.loads(hook.read_text("utf8")) if hook.exists() else {}
    entry = {
        "matcher": "Bash|Shell|exec_command|shell_command" if host == "codex" else "run_command",
        "hooks": [
            {
                "type": "command",
                "command": command(
                    [binary("right-again-hook"), "--host", host, "--root", str(root)]
                ),
                "timeout": 5,
            }
        ],
    }
    changes = {}
    instructions = []
    if host == "codex":
        handlers = config.setdefault("hooks", {}).setdefault("PostToolUse", [])
        if entry in handlers:
            if remove:
                handlers.remove(entry)
        elif not remove:
            handlers.append(entry)
        path = folder / "config.toml"
        if path.is_symlink():
            raise ValueError("unsafe config path")
        doc = tomlkit.parse(path.read_text("utf8")) if path.exists() else tomlkit.document()
        servers = doc.setdefault("mcp_servers", {})
        mcp = {"command": binary("right-again-mcp"), "args": ["--host", host, "--root", str(root)]}
        if "right_again" in servers and servers["right_again"] != mcp:
            raise ValueError("name already registered with different settings")
        if remove:
            servers.pop("right_again", None)
        else:
            servers["right_again"] = mcp
        changes[path] = tomlkit.dumps(doc)
    else:
        payload = {"PostToolUse": [entry]}
        if config.get("right-again", payload) != payload:
            raise ValueError("existing hook differs")
        if remove:
            config.pop("right-again", None)
        else:
            config["right-again"] = payload
        path = folder / "mcp_config.json"
        if path.is_symlink():
            raise ValueError("unsafe config path")
        doc = json.loads(path.read_text("utf8")) if path.exists() else {}
        servers = doc.setdefault("mcpServers", {})
        mcp = {"command": binary("right-again-mcp"), "args": ["--host", host, "--root", str(root)]}
        if "right_again" in servers and servers["right_again"] != mcp:
            raise ValueError("name already registered with different settings")
        if remove:
            servers.pop("right_again", None)
        else:
            servers["right_again"] = mcp
        changes[path] = json.dumps(doc, indent=2) + "\n"
    changes[hook] = json.dumps(config, indent=2) + "\n"
    if apply:
        folder.mkdir(exist_ok=True)
        for path, content in changes.items():
            if path.exists() or not remove:
                path.write_text(content, encoding="utf8")
    return {
        "applied": apply,
        "remove": remove,
        "workspace_files": [str(k) for k in changes],
        "hook": entry,
        "manual_user_registration": instructions,
    }


def doctor(store):
    try:
        project, setting = store.binding()
        rows = store.history(limit=500)
    except ValueError:
        project, setting, rows = None, None, []
    hosts = {}
    for host, path in (("codex", shutil.which("codex")), ("antigravity", agy())):
        version = None
        if path:
            try:
                output = subprocess.run(
                    [path, "--version"], timeout=8, capture_output=True, text=True
                )
                if output.returncode == 0:
                    version = output.stdout.strip()[:80]
            except (OSError, subprocess.TimeoutExpired):
                pass
        relevant = [r["kind"] for r in rows if r["source"] == host]
        hosts[host] = {
            "binary": bool(path),
            "version": version,
            "hook_seen": "event" in relevant,
            "activity_seen": any(k != "event" for k in relevant),
            "live_mcp": "requires client check",
        }
    return {
        "adapter": __version__,
        "project": project,
        "setting": setting,
        "hosts": hosts,
        "mcp_executable": Path(binary("right-again-mcp")).is_file(),
    }
