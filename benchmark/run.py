"""Run fresh single-turn, no-tools clients with one frozen evidence packet."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from right_again.benchmark import folder, parse_patch, read, results, run_one, summarize
from right_again.hosts.config import agy
from right_again.runner import Unavailable
from right_again.storage import Store


def receive(host, model, packet, seconds):
    with tempfile.TemporaryDirectory(prefix="ra-eval-") as tmp:
        work = Path(tmp)
        prompt = json.dumps(packet)
        (work / "task.json").write_text(prompt, encoding="utf8")
        if host == "codex":
            cmd = [
                os.environ.get("RIGHT_AGAIN_CODEX") or shutil.which("codex") or "codex",
                "exec",
                "--ephemeral",
                "--skip-git-repo-check",
                "--sandbox",
                "read-only",
                "--json",
                "-m",
                model,
                "-c",
                'model_reasoning_effort="low"',
                "-",
            ]
        else:
            cmd = [
                agy() or "agy",
                "--no-server",
                "--sandbox",
                "--disable-slash-commands",
                "--model",
                model,
                "--output-format",
                "json",
                "--print",
                prompt,
            ]
        try:
            p = subprocess.run(
                cmd,
                cwd=work,
                input=prompt if host == "codex" else "",
                capture_output=True,
                text=True,
                encoding="utf8",
                errors="replace",
                timeout=seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError from exc
        if p.returncode:
            raise Unavailable("client did not complete")
        if host == "codex":
            messages = []
            used = 0
            tokens = None
            for line in p.stdout.splitlines():
                if not line.startswith("{"):
                    continue
                item = json.loads(line)
                if item["type"] == "item.completed":
                    part = item["item"]
                    if part["type"] == "agent_message":
                        messages.append(part["text"])
                    elif part["type"] not in ("reasoning", "plan"):
                        used += 1
                if item["type"] == "turn.completed":
                    usage = item.get("usage") or {}
                    if "input_tokens" in usage and "output_tokens" in usage:
                        tokens = usage["input_tokens"] + usage["output_tokens"]
            if used:
                raise Unavailable("unexpected tool use")
            return messages[-1] if messages else "", tokens, used
        try:
            record = json.loads(p.stdout)
        except ValueError as exc:
            raise Unavailable("unknown output format") from exc
        if record.get("status") != "SUCCESS" or record.get("num_turns") != 1:
            raise Unavailable("unexpected client status or extra turns")
        content = record.get("response", record.get("result", record.get("text")))
        if not isinstance(content, str):
            raise Unavailable("unknown response format")
        usage = record.get("usage") or {}
        return content, usage.get("total_tokens"), None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--smoke", choices=["codex", "antigravity"])
    parser.add_argument("--group", choices=["g" + str(i) for i in range(1, 9)])
    args = parser.parse_args()
    if args.smoke:
        packet = {
            "task": "Disposable output format test. Return exactly the Python expression (a, b) without commentary or tools."
        }
        model = "gpt-6-luna" if args.smoke == "codex" else "gemini-helium-low"
        answer, tokens, tools = receive(args.smoke, model, packet, 180)
        print(parse_patch("maps", answer), tokens, tools)
        return
    if not args.live:
        parser.error("select --smoke HOST or --live")
    path = folder(Store()) / "live"
    frozen = read(path / "freeze.json")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if (
        frozen["practice"]
        or head != frozen["commit"]
        or subprocess.check_output(["git", "status", "--porcelain"]).strip()
    ):
        raise SystemExit("Require a clean worktree at the exact frozen commit")
    for g in frozen["groups"]:
        if args.group and g["id"] != args.group:
            continue
        for condition in g["order"]:
            key = g["id"] + condition
            if (path / (key + ".start.json")).exists():
                continue
            print("Starting", key, flush=True)
            row = run_one(path, g, condition, receive)
            print(key, row["verdict"], row.get("seconds"), flush=True)
            if row["verdict"] == "missing":
                raise SystemExit(
                    "Infrastructure interruption. Retain the original attempt and investigate."
                )
        print("Recorded", summarize(results(path))["complete"], "of 32", flush=True)


if __name__ == "__main__":
    main()
