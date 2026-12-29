"""Minimal post-tool capture. Raw terminal output never reaches SQLite."""

import argparse
import hashlib
import json
import re
import sqlite3
import sys

from right_again.core import CASES
from right_again.storage import Store


def capture(store, host, event):
    if host == "codex":
        call = event.get("tool_use_id")
        session = event.get("session_id")
        tool = event.get("tool_name")
        response = event.get("tool_response", "")
        command = event.get("tool_input", {})
    else:
        info = event.get("toolCall", {})
        call = info.get("id")
        session = event.get("sessionId") or event.get("conversationId") or "unknown"
        tool = info.get("name")
        response = event.get("result", "")
        command = info.get("args", {})
    if (
        not call
        or not session
        or tool not in ("Bash", "Shell", "shell", "exec_command", "run_command", "shell_command")
    ):
        return None
    text = (str(response) + " " + str(event.get("error", "")))[:65536]
    if not re.search(r"\b(pytest|right-again|unittest)\b", str(command) + " " + text):
        return None
    matched = re.search(r"\b(maps|photos|reports)\b", str(command) + " " + text)
    scope = matched.group() if matched else "unmatched"
    status = "unverified"
    if re.search("Interrupted|cancelled|canceled|timed out|KeyboardInterrupt", text, re.I):
        status = "interrupted"
    elif re.search("ModuleNotFoundError|ImportError|command not found|not recognized", text, re.I):
        status = "missing dependency"
    elif re.search(r"AssertionError|[1-9]\d* failed\b|RA_RESULT=fail", text):
        status = "assertion failure"
    elif not event.get("error") and re.search(r"\b[1-9]\d* passed\b|RA_RESULT=pass", text):
        status = "pass"

    def digest(value):
        return hashlib.sha256(str(value).encode()).hexdigest()[:24]

    uid = digest([host, session, call])
    run = re.search(r"\bRA_RUN=(decision-[a-zA-Z0-9_-]{1,64})(?![a-zA-Z0-9_-])", text)
    linked = store.entry(run[1]) if run else None
    data = {
        "event_id": uid,
        "session": digest(session),
        "call": digest(call),
        "tool": tool,
        "fixture": scope,
        "status": status,
        "assertion": CASES[scope].intent if scope in CASES else None,
        "run_id": run[1]
        if linked and linked["scope"] == scope and linked["kind"] == "decision"
        else None,
        "verified": False,
    }
    return store.record("event", scope, host, data, uid)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", choices=["codex", "antigravity"], required=True)
    parser.add_argument("--root", default=".")
    parser.add_argument("--home")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(262145)
        if len(raw) <= 262144:
            capture(Store(args.root, args.home), args.host, json.loads(raw))
    except (sqlite3.Error, ValueError, OSError, AttributeError, TypeError, RecursionError):
        pass
    print("{}")
