"""Run only on a new, disposable practice root. No measurement happens here."""

import argparse
import json
import os
import subprocess
import tempfile
import uuid
from pathlib import Path

from right_again.core import CASES
from right_again.hosts.config import agy, binary, configure
from right_again.storage import Store


def client(host, root, model, prompt):
    tools = ["recall_lesson"] if "recall_lesson" in prompt else ["replay_case", "evaluate_check"]
    if host == "codex":
        executable = os.environ.get("RIGHT_AGAIN_CODEX", "codex")
        cmd = [
            executable,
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
            'mcp_servers.right_again.command="'
            + str(
                Path(os.sys.executable).with_name(
                    "right-again-mcp.exe" if os.name == "nt" else "right-again-mcp"
                )
            ).replace(chr(92), "/")
            + '"',
            "-c",
            'mcp_servers.right_again.args=["--host","codex","--root","'
            + root.as_posix()
            + '","--home","'
            + Store(root).home.as_posix()
            + '"]',
            *[
                arg
                for tool in tools
                for arg in ("-c", f'mcp_servers.right_again.tools.{tool}.approval_mode="approve"')
            ],
            "-",
        ]
    else:
        cmd = [agy(), "--no-server", "--sandbox", "--model", model, "--print", prompt]
    name = "right_again_" + uuid.uuid4().hex[:8]
    if host == "antigravity":
        cmd[-1] = prompt.replace("right_again", name)
        cmd[1:1] = [
            "--settings",
            json.dumps({"permissions": {"allow": [f"mcp({name}/{tool})" for tool in tools]}}),
        ]
        subprocess.run(
            [
                agy(),
                "mcp",
                "add",
                name,
                "--",
                binary("right-again-mcp"),
                "--host",
                host,
                "--root",
                str(root),
                "--home",
                str(Store(root).home),
            ],
            check=True,
        )
    try:
        result = subprocess.run(
            cmd,
            cwd=root,
            input=prompt if host == "codex" else "",
            text=True,
            encoding="utf8",
            errors="replace",
            capture_output=True,
            timeout=160,
            check=False,
        )
    finally:
        if host == "antigravity":
            subprocess.run([agy(), "mcp", "remove", name], check=True)
    print("Exit", result.returncode)
    for text in (result.stdout, result.stderr):
        for line in text.splitlines()[-16:]:
            print(line[:180].replace(str(Path.home()), "[home]"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host", choices=["codex", "antigravity"])
    parser.add_argument("case", choices=list(CASES))
    parser.add_argument("model")
    parser.add_argument("--receive", action="store_true")
    opts = parser.parse_args()
    home = Store()
    project = home.binding()[0]
    case = opts.case
    spec = CASES[case]
    with tempfile.TemporaryDirectory(prefix="ra-practice-") as tmp:
        root = Path(tmp).resolve()
        store = Store(root)
        store.bind("beta" if opts.receive else "alpha", project)
        configure(root, opts.host, apply=True)
        uid = uuid.uuid4().hex[:12]
        prompt = (
            "This is a disposable MCP compatibility test. Use only right_again MCP tools. "
            "Do not inspect files, run commands or access other services. Use request_id "
            + uid
            + ". "
        )
        if opts.receive:
            prompt += f"Call recall_lesson exactly once for interface {spec.interface} and intent {spec.intent}. Report observation and action."
        else:
            definition = {
                "maps": "project takes two integers between -80 and 80 representing a reference longitude and latitude. The exporter may reverse axes.",
                "photos": "decode takes one EXIF orientation tag among 1, 3, 6 and 8. The decoder may or may not turn tagged photos already.",
                "reports": "count takes an empty array and observes the default grouping behavior.",
            }[case]
            prompt += (
                f"Case {case}. {definition} Call replay_case for actions original and "
                f"{', '.join(spec.actions)} with both fixtures alpha and beta. Then choose your own useful input for "
                f"evaluate_check using operation {spec.operation}. Call evaluate_check once. State its status."
            )
        client(opts.host, root, opts.model, prompt)
        result = store.lookup(("decision-" if opts.receive else "check-") + uid)
        print("Verified journal receipt:", result and result["status"])
        if not result:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
