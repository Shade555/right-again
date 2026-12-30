"""Offline public report. No client, remote data, project binding or pilot writes."""

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path
from statistics import median

from field_study import CASES, EXAMPLE, KEYS, MODEL, PROFILES, SLOTS, config, digest, grade, task
from jinja2 import Environment, FileSystemLoader

from right_again.imports import calibrate, inspect_imports
from right_again.storage import Store

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "evidence"
LABELS = {
    "calendar": "Calendar",
    "settlement": "Settlement",
    "migration": "Migration",
    "mixed": "Mixed batch",
}
USAGE = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
OUTCOMES = {
    "pass",
    "scope",
    "invalid",
    "unsupported",
    "unsafe-edit",
    "incorrect",
    "timeout",
    "outage",
}


def require(condition):
    if not condition:
        raise ValueError("field ledger failed validation")


def validate(data):
    require(set(data) == {"commit", "model", "rows", "seed_commitment"})
    require(data["model"] == MODEL and re.fullmatch("[a-f0-9]{40}", data["commit"]))
    require(re.fullmatch("[a-f0-9]{64}", data["seed_commitment"]))
    hashes = {}
    for i, (r, slot) in enumerate(zip(data["rows"], SLOTS, strict=True)):
        require(
            set(r)
            <= {
                "slot",
                "case",
                "effort",
                "tool",
                "outcome",
                "checkout",
                "ms",
                "calls",
                "verified",
                "abstained",
                "before_edit",
                "shell",
                "completed",
                "suggested",
                "submitted",
                "exit",
                *USAGE,
            }
        )
        require(
            type(r["slot"]) is int
            and r["slot"] == i
            and (r["case"], r["effort"], r["tool"]) == slot
        )
        require(r["outcome"] in OUTCOMES and type(r["tool"]) is bool)
        require(re.fullmatch("[a-f0-9]{64}", r["checkout"]))
        require(hashes.setdefault(r["case"], r["checkout"]) == r["checkout"])
        for k, v in r.items():
            if k in {"case", "effort", "outcome", "checkout"}:
                continue
            if k in {"tool", "before_edit", "completed"}:
                require(type(v) is bool)
            elif k in {"submitted", "suggested"}:
                require(v is None or (type(v) is int and v in range(len(PROFILES))))
            else:
                require(type(v) is int and (k == "exit" or v >= 0))
        if r["outcome"] in ("timeout", "outage"):
            continue
        require(r["completed"] and r["exit"] == 0)
        require(r["calls"] >= r["verified"] + r["abstained"])
        require(r["tool"] or r["calls"] == 0)
        before, target = CASES[r["case"]]
        if r["outcome"] == "pass":
            require(r["submitted"] == (before if target is None else target))
    require(len(set(hashes.values())) == len(CASES))


def stats(rows):
    done = [r for r in rows if r.get("completed") and r.get("exit") == 0]

    def cost(key):
        values = [r[key] for r in done if key in r]
        return f"{sum(values):,}" if values and len(values) == len(done) else "—"

    return dict(
        assigned=len(rows),
        done=len(done),
        passed=sum(r["outcome"] == "pass" for r in rows),
        seconds=f"{median(r['ms'] for r in done) / 1000:.1f}" if done else "—",
        costs=[cost(k) for k in USAGE],
        shell=sum(r["shell"] for r in done),
        calls=sum(r.get("calls", 0) > 0 for r in done),
        verified=sum(r.get("verified", 0) > 0 for r in done),
        abstained=sum(r.get("abstained", 0) > 0 for r in done),
        prior=sum(r.get("before_edit", False) for r in done),
        matches=sum(
            r.get("verified", 0) > 0
            and r.get("suggested") is not None
            and r.get("suggested") == r.get("submitted")
            for r in done
        ),
    )


def practice():
    with tempfile.TemporaryDirectory() as path:
        root = Path(path) / "example"
        root.mkdir()
        store = Store(root, Path(path) / "state")
        store.bind("unknown")
        (root / "history.csv").write_bytes((EXAMPLE / "history.csv").read_bytes())
        (root / "partner.toml").write_bytes(config(PROFILES[0]))
        calibrate(store)
        sample = (EXAMPLE / "incoming.csv").read_text()
        cards = []
        for name, body in [
            (
                "Original",
                'posted,amount,received\n03/07/2025,40,1741382400\n21/04/2025,"-9,75",1745193600\n',
            ),
            ("Switched", sample),
            ("Ambiguous", sample.replace("04/21", "04/09")),
        ]:
            (root / "incoming.csv").write_text(body)
            result = inspect_imports(store)
            cards.append((name, body, result))
        require([c[2]["status"] for c in cards] == ["verified", "verified", "abstained"])
        return cards


def context(data):
    validate(data)
    rows = data["rows"]
    arms = [[r for r in rows if r["tool"] == flag] for flag in (False, True)]
    primary = [stats([r for r in arm if r["case"] != "mixed"]) for arm in arms]
    controls = [stats([r for r in arm if r["case"] == "mixed"]) for arm in arms]
    pairs = list(zip(*arms, strict=True))
    deltas = [
        int(b["outcome"] == "pass") - int(a["outcome"] == "pass")
        for a, b in pairs
        if a["case"] != "mixed"
    ]
    effort = [
        (e.title(), name, stats([r for r in arm if r["effort"] == e]))
        for e in ("low", "high")
        for name, arm in zip(("Codex", "Installed"), arms, strict=True)
    ]
    return dict(
        data=data,
        primary=primary,
        controls=controls,
        pairs=pairs,
        installed=stats(arms[1]),
        rescues=deltas.count(1),
        regressions=deltas.count(-1),
        effort=effort,
        labels=LABELS,
        cards=practice(),
        keys=KEYS,
        profiles=PROFILES,
        cases=CASES,
    )


def reconcile(folder):
    """Recheck retained metadata against private starts, generated files and expected outputs."""
    private = json.loads((folder / "private.json").read_text())
    data = json.loads((folder / "field.json").read_text())
    validate(data)
    seed = private["seed"]
    require(data["commit"] == private["commit"])
    require(data["seed_commitment"] == hashlib.sha256(seed.encode()).hexdigest())
    require(private["slots"] == list(map(list, SLOTS)))
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for i, row in enumerate(data["rows"]):
            start = json.loads((folder / f"{i}.start").read_text())
            require(
                start
                == dict(
                    slot=i,
                    case=row["case"],
                    effort=row["effort"],
                    tool=row["tool"],
                    outcome="outage",
                )
            )
            require(json.loads((folder / f"{i}.json").read_text()) == row)
            files, hidden = task(seed, row["case"])
            require(digest(files) == row["checkout"])
            if row["outcome"] not in {"pass", "incorrect"}:
                continue
            for name, content in files.items():
                (root / name).write_bytes(content)
            (root / "partner.toml").write_bytes(config(PROFILES[row["submitted"]]))
            require(grade(root, files, hidden) == (row["outcome"], row["submitted"]))
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--audit", type=Path, help="Check private receipts against the public ledger"
    )
    opts = parser.parse_args()
    ctx = context(json.loads((PUBLIC / "field.json").read_text(encoding="utf8")))
    if opts.audit:
        require(reconcile(opts.audit) == ctx["data"])
    env = Environment(
        loader=FileSystemLoader(HERE), autoescape=True, trim_blocks=True, lstrip_blocks=True
    )
    for template, filename in [("study.html", "field-study.html"), ("study.md", "FIELD.md")]:
        result = env.get_template(template).render(**ctx).strip() + "\n"
        dest = PUBLIC / filename
        if opts.check:
            require(dest.read_text(encoding="utf8") == result)
        else:
            dest.write_text(result, encoding="utf8")


if __name__ == "__main__":
    main()
