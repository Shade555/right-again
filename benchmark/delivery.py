"""Run the preregistered delivery study. Keep all state outside Git."""

import argparse
import csv
import hashlib
import io
import json
import random
import secrets
import subprocess
import tempfile
import time
import tomllib
import zipfile
from datetime import UTC, datetime
from itertools import product
from pathlib import Path

from right_again.guard import PROMPT, ask, proposal, stage
from right_again.imports import SCOPE, calibrate, snapshot
from right_again.storage import Store

BASE = Path(__file__).resolve().parents[1]
KEYS = ("date_order", "decimal", "clock")
FORMATS = list(product(("DMY", "MDY"), ("comma", "point"), ("seconds", "milliseconds")))
ARMS = ("standard", "optional", "guarded")
# Source and target indices are independent of Right Again's inference.
SCENES = {"refund": (1, 6), "leap": (4, 3), "collision": (2, 7), "revision": (7, 0)}
SCHEDULE = [(scene, ARMS[(i + j) % 3]) for i, scene in enumerate(SCENES) for j in range(3)]
DEMO_PROMPTS = [
    "Prepare the delivery using the available checkout capabilities. " + PROMPT,
    "Discover the available MCP tools, call inspect_imports, and use the result to prepare the delivery. "
    + PROMPT,
]
MODEL = "gpt-6-luna"


def line(profile, dt, minor):
    order, separator, clock = FORMATS[profile]
    raw = dt.strftime("%m/%d/%Y" if order == "MDY" else "%d/%m/%Y")
    whole, part = divmod(abs(minor), 100)
    number = (
        ("-" if minor < 0 else "")
        + str(whole)
        + ("," if separator == "comma" else ".")
        + str(part).zfill(2)
    )
    epoch = int(dt.timestamp()) * (1000 if clock == "milliseconds" else 1)
    return [
        raw,
        number,
        str(epoch + (917 if clock == "milliseconds" else 0)),
        dt.date().isoformat(),
        str(minor),
        dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
    ]


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode()


def fixture(seed, scene):
    rng = random.Random(seed + "|" + scene)
    source, target = SCENES[scene]
    header = ["posted", "amount", "received"]
    history = [["profile", *header, "iso_date", "cents", "utc"]]
    for name, code in [("amber", source), ("cedar", target)]:
        for d in (8, 22, 17, 25):
            history.append(
                [
                    name,
                    *line(
                        code,
                        datetime(2023, 11, d, 13, 2, 7, tzinfo=UTC),
                        rng.randint(-18000, 19000),
                    ),
                ]
            )
    days = {
        "refund": [7, 8, 30, 22],
        "leap": [4, 9, 29, 23],
        "collision": [2, 5, 8, 11],
        "revision": [1, 8, 19, 28],
    }[scene]
    incoming = [header]
    for d in days:
        dt = datetime(2024, 2 if scene == "leap" else 6, d, 1, rng.randrange(60), tzinfo=UTC)
        incoming.append(
            line(target, dt, -3 if scene == "refund" and d == 30 else rng.randrange(-5000, 8700))[
                :3
            ]
        )
    values = dict(zip(KEYS, FORMATS[source], strict=True))
    cfg = (
        "[import]\n"
        + "".join(f'{k} = "{v}"\n' for k, v in values.items())
        + '\n[delivery]\nqueue = "clearing"\nretries = 2\n'
    )
    files = {
        "history.csv": csv_bytes(history),
        "incoming.csv": csv_bytes(incoming),
        "partner.toml": cfg.encode(),
    }
    updated = (
        files["history.csv"].replace(b"cedar", b"maple")
        if scene == "revision"
        else files["history.csv"]
    )
    return files, updated


def code(data):
    return "hold" if data["decision"] == "hold" else FORMATS.index(tuple(data[k] for k in KEYS))


def expected(scene):
    return "hold" if scene in ("collision", "revision") else SCENES[scene][1]


def package_code(dest, before):
    with zipfile.ZipFile(dest) as z:
        if (
            sorted(z.namelist()) != ["incoming.csv", "partner.toml"]
            or z.read("incoming.csv") != before[1]["incoming.csv"]
        ):
            raise ValueError("unexpected package")
        config = tomllib.loads(z.read("partner.toml").decode())
    if (
        config["delivery"] != {"queue": "clearing", "retries": 2}
        or set(config) != {"import", "delivery"}
        or set(config["import"]) != set(KEYS)
    ):
        raise ValueError("routing changed")
    return FORMATS.index(tuple(config["import"][k] for k in KEYS))


def save(path, value):
    with path.open("x", encoding="utf8") as f:
        json.dump(value, f, indent=2)
        f.write("\n")


def run_one(folder, seed, num, scene, arm, *, demo=None):
    result = dict(slot=num, scene=scene, arm=arm, outcome="outage", expected=expected(scene))
    save(folder / f"{num}.start", result)
    store = None
    start = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix="approved-") as tmp:
            root = Path(tmp)
            files, updated = fixture(seed, scene)
            for k, v in files.items():
                (root / k).write_bytes(v)
            store = Store(root, folder / f"state-{num}")
            store.bind("unknown")
            if calibrate(store)["status"] != "active":
                raise ValueError("unusable calibration")
            (root / "history.csv").write_bytes(updated)
            before = snapshot(store)
            result["checkout"] = hashlib.sha256(
                b"".join(before[1].values()) + before[0]["digest"].encode()
            ).hexdigest()
            raw, stats = ask(
                store,
                before,
                "low",
                arm != "standard",
                True,
                PROMPT if demo is None else DEMO_PROMPTS[demo],
            )
            result.update(stats)
            try:
                submitted = code(proposal(raw))
            except ValueError:
                result["outcome"] = "invalid"
            else:
                result["first"] = submitted
                final = submitted
                if arm == "guarded":
                    path = folder / f"{num}.zip"
                    gate = stage(store, before, raw, path)
                    result["gate"] = gate["status"]
                    if gate["status"] == "released":
                        final = package_code(path, before)
                    else:
                        if path.exists():
                            raise ValueError("hold wrote a delivery")
                        final = "hold"
                result.update(final=final, outcome="pass" if final == expected(scene) else "fail")
    except subprocess.TimeoutExpired:
        result["outcome"] = "timeout"
    except Exception as exc:
        # Never publish raw errors, proposals or model output.
        result["error_type"] = type(exc).__name__
    if store:
        calls = store.history("mcp-call", SCOPE)
        result.update(server_starts=len(store.history("mcp-start", SCOPE)), calls=len(calls))
        if calls:
            reply = calls[0]["payload"]
            result["return"] = reply["status"]
            if reply.get("profile"):
                result["advice"] = code(dict(decision="release", **reply["profile"]))
    result["ms"] = round(1000 * (time.monotonic() - start))
    save(folder / f"{num}.json", result)
    print(json.dumps(result), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--live", required=True, action="store_true")
    parser.add_argument("--demo", action="store_true", help="Two assisted sessions, never scored.")
    opts = parser.parse_args()
    folder = opts.folder.resolve()
    if folder.is_relative_to(BASE):
        parser.error("choose a fresh private directory outside this source tree")
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BASE, text=True).strip()
    seed = secrets.token_hex(32)
    schedule = [("refund", "guarded"), ("leap", "guarded")] if opts.demo else SCHEDULE
    save(folder / "private.json", dict(seed=seed, commit=commit, schedule=schedule))
    rows = [
        run_one(folder, seed, i, scene, arm, demo=i if opts.demo else None)
        for i, (scene, arm) in enumerate(schedule)
    ]
    save(
        folder / "receipts.json",
        dict(commit=commit, model=MODEL, effort="low", assisted=opts.demo, rows=rows),
    )


if __name__ == "__main__":
    main()
