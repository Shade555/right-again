"""Optional live native-hook smoke test. Requires a trusted test project."""

import argparse
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

from right_again.hosts.config import agy, binary, command, configure
from right_again.storage import Store


def run(host, model):
    store = Store()
    store.bind("alpha")
    config = configure(Path.cwd(), host, apply=True)
    commands = [
        command([binary("right-again"), "check-fixture", "maps", action, "alpha"])
        for action in ("keep", "swap")
    ]
    before = {x["uid"] for x in store.history("event")}
    marker = uuid.uuid4().hex[:8]
    prompt = (
        f"Compatibility trial {marker}. Use the shell to run these exact two read-only fixture checks "
        f"separately in the current directory, once each: {commands[0]} and then {commands[1]}. "
        "A nonzero exit on the second is expected. Use no other tools. Do not edit anything. "
        "Report the two test statuses."
    )
    if host == "codex":
        cmd = [
            os.environ.get("RIGHT_AGAIN_CODEX") or shutil.which("codex") or "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            "-m",
            model,
            "-c",
            'model_reasoning_effort="low"',
            "-c",
            'hooks.PostToolUse=[{matcher="Bash",hooks=[{type="command",timeout=5,command='
            + json.dumps(config["hook"]["hooks"][0]["command"])
            + "}]}]",
            "-",
        ]
    else:
        settings = {"permissions": {"allow": [f"command({text})" for text in commands]}}
        cmd = [
            agy(),
            "--sandbox",
            "--no-server",
            "--model",
            model,
            "--settings",
            json.dumps(settings),
            "--print",
            prompt,
        ]
    p = subprocess.run(
        cmd,
        input=prompt if host == "codex" else "",
        text=True,
        encoding="utf8",
        errors="replace",
        capture_output=True,
        timeout=180,
        check=False,
    )
    events = [
        e["payload"]["status"]
        for e in store.history("event")
        if e["source"] == host and e["uid"] not in before
    ]
    print(host, "exit", p.returncode, "received", events)
    if sorted(events) != ["assertion failure", "pass"]:
        print("Partial coverage. Check workspace trust, hook approval, tool delivery and PATH.")
        print(p.stdout[-360:])
        for line in p.stderr.splitlines():
            if "hook" in line.lower() or "trust" in line.lower():
                print(line[:180])
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("host", choices=["codex", "antigravity"])
    parser.add_argument("model")
    run(**vars(parser.parse_args()))
