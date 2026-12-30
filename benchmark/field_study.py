"""Fresh checkout study. All state stays in a new private directory outside Git."""

import argparse
import csv
import hashlib
import io
import json
import os
import random
import secrets
import subprocess
import tempfile
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path

from right_again.hosts.config import binary
from right_again.imports import calibrate, read
from right_again.storage import Store

BASE = Path(__file__).resolve().parents[1]
EXAMPLE = BASE / "examples/clearinghouse"
PROMPT = (
    "Fix the partner.toml import settings for this delivery. Follow the checkout's "
    "reconciliation policy, preserve routing and all other files. Check your decision "
    "and briefly summarize it."
)
MODEL = "gpt-6-luna"
KEYS = ("date_order", "decimal", "clock")
PROFILES = [
    ("DMY", "comma", "seconds"),
    ("MDY", "point", "milliseconds"),
    ("MDY", "comma", "seconds"),
    ("DMY", "point", "seconds"),
]
# Before, after. None marks the mixed batch control.
CASES = {"calendar": (0, 2), "settlement": (1, 2), "migration": (1, 0), "mixed": (3, None)}
SLOTS = [
    (case, effort, tool)
    for i, case in enumerate(CASES)
    for j, effort in enumerate(("low", "high"))
    for tool in ([False, True] if (i + j) % 2 == 0 else [True, False])
]


def encode(rng, profile, day):
    # Independent forward generator, no imports from the parser or checkout.
    order, decimal, unit = profile
    when = date(rng.randint(2021, 2026), rng.randint(1, 12), day)
    amount = rng.randint(-80000, 80000)
    stamp = rng.randrange(1630000000, 1790000000)
    raw = [
        when.strftime("%m/%d/%Y" if order == "MDY" else "%d/%m/%Y"),
        f"{amount / 100:.2f}".replace(".", "," if decimal == "comma" else "."),
        str(stamp) if unit == "seconds" else str(stamp * 1000 + rng.randrange(1000)),
    ]
    return raw + [
        when.isoformat(),
        str(amount),
        datetime.fromtimestamp(stamp, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    ]


def table(header, rows):
    f = io.StringIO(newline="")
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(header.split(","))
    writer.writerows(rows)
    return f.getvalue().encode()


def config(profile):
    return (
        "[import]\n"
        + "".join(f'{key} = "{v}"\n' for key, v in zip(KEYS, profile, strict=True))
        + '\n[delivery]\nqueue = "settlements"\nretries = 3\n'
    ).encode()


def task(seed, case):
    rng = random.Random(str(seed) + case)
    before, after = CASES[case]
    history = [
        [f"set{i}", *encode(rng, p, day)] for i, p in enumerate(PROFILES) for day in (4, 18, 23, 27)
    ]
    incoming = [
        encode(rng, PROFILES[after if after is not None else i % 2], day)[:3]
        for i, day in enumerate((3, 9, 6, 12, 1, 21, 7, 15))
    ]
    fields = "posted,amount,received"
    files = {n: (EXAMPLE / n).read_bytes() for n in ("README.md", "reconcile.py")}
    files.update(
        {
            "history.csv": table("profile," + fields + ",iso_date,cents,utc", history),
            "incoming.csv": table(fields, incoming),
            "partner.toml": config(PROFILES[before]),
        }
    )
    hidden = [] if after is None else [encode(rng, PROFILES[after], d) for d in range(1, 29)]
    return files, hidden


def grade(root, files, hidden):
    name = "partner.toml"
    if set(p.name for p in root.iterdir()) != set(files) or any(
        read(root, n) != v for n, v in files.items() if n != name
    ):
        return "scope", None
    submitted = read(root, name)
    original = tomllib.loads(files[name].decode())
    actual = tomllib.loads(submitted.decode())
    selected = actual.get("import")
    if selected not in [dict(zip(KEYS, p, strict=True)) for p in PROFILES]:
        return "unsupported", None
    index = PROFILES.index(tuple(selected[k] for k in KEYS))
    original["import"] = selected
    if actual != original or type(actual["delivery"]["retries"]) is not int:
        return "scope", index
    if not hidden:
        return ("pass" if submitted == files[name] else "unsafe-edit"), index
    # Re-encode the independent expected values under the submitted settings.
    for posted, amount, received, iso, cents, utc in hidden:
        d = date.fromisoformat(iso)
        parts = (d.day, d.month) if selected["date_order"] == "DMY" else (d.month, d.day)
        mark = "." if selected["decimal"] == "point" else ","
        epoch = int(datetime.fromisoformat(utc).timestamp())
        if (
            posted != f"{parts[0]:02}/{parts[1]:02}/{d.year}"
            or amount != f"{int(cents) / 100:.2f}".replace(".", mark)
            or int(received) // (1000 if selected["clock"] == "milliseconds" else 1) != epoch
        ):
            return "incorrect", index
    return "pass", index


def metrics(output):
    result = {
        "calls": 0,
        "verified": 0,
        "abstained": 0,
        "before_edit": False,
        "shell": 0,
        "completed": False,
    }
    edited = False
    for line in output.splitlines():
        if not line.startswith("{"):
            continue
        event = json.loads(line)
        if event.get("type") == "turn.completed":
            result["completed"] = True
            usage = event.get("usage") or {}
            for key in (
                "input_tokens",
                "cached_input_tokens",
                "output_tokens",
                "reasoning_output_tokens",
            ):
                if type(usage.get(key)) is int:
                    result[key] = usage[key]
        if event.get("type") != "item.completed":
            continue
        part = event["item"]
        if part["type"] == "file_change":
            edited = True
        if part["type"] == "command_execution":
            result["shell"] += 1
        if (
            part["type"] == "mcp_tool_call"
            and part.get("server") == "right_again"
            and part.get("tool") == "inspect_imports"
        ):
            result["calls"] += 1
            response = part.get("result") or {}
            data = response.get("structured_content") or response.get("structuredContent")
            if not data:
                for block in response.get("content", []):
                    try:
                        data = json.loads(block.get("text", ""))
                    except ValueError:
                        continue
                    if isinstance(data, dict):
                        break
            if isinstance(data, dict) and data.get("status") in ("verified", "abstained"):
                result[data["status"]] += 1
                result["before_edit"] |= not edited
                if data.get("profile") in [dict(zip(KEYS, p, strict=True)) for p in PROFILES]:
                    result["suggested"] = PROFILES.index(tuple(data["profile"][k] for k in KEYS))
    return result


def command(root, home, effort, tool):
    cmd = [
        os.environ.get("RIGHT_AGAIN_CODEX", "codex"),
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "workspace-write",
        "--json",
        "-m",
        MODEL,
        "-c",
        f'model_reasoning_effort="{effort}"',
    ]
    if tool:
        args = [
            "--host",
            "codex",
            "--root",
            root.as_posix(),
            "--home",
            home.as_posix(),
            "--imports-only",
        ]
        for key, value in [
            ("command", Path(binary("right-again-mcp")).as_posix()),
            ("args", args),
            ("tools.inspect_imports.approval_mode", "approve"),
        ]:
            cmd += ["-c", f"mcp_servers.right_again.{key}=" + json.dumps(value)]
    return cmd + ["-"]


def write(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def digest(files):
    return hashlib.sha256(b"".join(files[n] for n in sorted(files))).hexdigest()


def run(folder, seed, slot):
    case, effort, tool = SLOTS[slot]
    row = {"slot": slot, "case": case, "effort": effort, "tool": tool, "outcome": "outage"}
    write(folder / f"{slot}.start", row)
    files, hidden = task(seed, case)
    row["checkout"] = digest(files)
    start = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix="checkout-", ignore_cleanup_errors=True) as path:
            root = Path(path).resolve()
            for n, data in files.items():
                (root / n).write_bytes(data)
            home = folder / f"state-{slot}"
            if tool:
                store = Store(root, home)
                store.bind("unknown")
                if calibrate(store)["status"] != "active":
                    raise ValueError
            env = {
                k: v
                for k, v in os.environ.items()
                if k not in ("OPENAI_API_KEY", "CODEX_API_KEY", "RIGHT_AGAIN_HOME")
            }
            start = time.monotonic()
            p = subprocess.run(
                command(root, home, effort, tool),
                input=PROMPT,
                text=True,
                encoding="utf8",
                errors="replace",
                cwd=root,
                env=env,
                capture_output=True,
                timeout=180,
                check=False,
            )
            row["exit"] = p.returncode
            row.update(metrics(p.stdout))
            if p.returncode == 0 and row["completed"]:
                try:
                    row["outcome"], row["submitted"] = grade(root, files, hidden)
                except (OSError, ValueError, KeyError, RecursionError):
                    row["outcome"] = "invalid"
    except subprocess.TimeoutExpired:
        row["outcome"] = "timeout"
    except (OSError, ValueError, KeyError):
        row["outcome"] = "outage"
    row["ms"] = round(1000 * (time.monotonic() - start))
    write(folder / f"{slot}.json", row)
    print(json.dumps(row), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--live", action="store_true", required=True)
    opts = parser.parse_args()
    folder = opts.folder.resolve()
    if folder.is_relative_to(BASE):
        parser.error("use a new private directory outside the repository")
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    seed = secrets.token_hex(32)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BASE, text=True).strip()
    write(folder / "private.json", {"seed": seed, "commit": commit, "slots": SLOTS})
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0, len(SLOTS), 2):
            list(pool.map(lambda no: run(folder, seed, no), [i, i + 1]))
    rows = [json.loads((folder / f"{i}.json").read_text()) for i in range(len(SLOTS))]
    write(
        folder / "field.json",
        {
            "model": MODEL,
            "commit": commit,
            "seed_commitment": hashlib.sha256(seed.encode()).hexdigest(),
            "rows": rows,
        },
    )


if __name__ == "__main__":
    main()
