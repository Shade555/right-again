"""Validate public receipts and, when available, reconcile against private starts and ZIPs."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from delivery import BASE, FORMATS, MODEL, SCENES, SCHEDULE, expected, fixture, package_code
from jinja2 import Environment, FileSystemLoader

from right_again.imports import SCOPE

PUBLIC = BASE / "evidence"
COMMIT = "22e1ea83488418b1ff27843273070c9364404a55"
USAGE = {"input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens"}
NUMBERS = {"ms", "shell", "server_starts", "calls", "slot", *USAGE}
LABELS = {
    "refund": "Small refund",
    "leap": "Leap day",
    "collision": "Ambiguous dates",
    "revision": "Replaced catalog",
}


def require(b):
    if not b:
        raise ValueError("inconsistent delivery receipts")


def validate(data, assisted):
    require(set(data) == {"assisted", "commit", "rows", "effort", "model"})
    require(data["assisted"] is assisted and data["commit"] == COMMIT)
    require(data["model"] == MODEL and data["effort"] == "low")
    schedule = [("refund", "guarded"), ("leap", "guarded")] if assisted else SCHEDULE
    hashes = {}
    for i, (row, (name, arm)) in enumerate(zip(data["rows"], schedule, strict=True)):
        require(row["slot"] == i and row["scene"] == name and row["arm"] == arm)
        require(
            set(row)
            <= NUMBERS
            | {
                "scene",
                "arm",
                "outcome",
                "expected",
                "checkout",
                "first",
                "final",
                "gate",
                "return",
                "advice",
                "error_type",
            }
        )
        require(all(type(v) is int and v >= 0 for k, v in row.items() if k in NUMBERS))
        require(
            row.get("error_type", "")
            in (
                "",
                "OSError",
                "ValueError",
                "KeyError",
                "PermissionError",
                "FileNotFoundError",
                "OperationalError",
                "UnicodeDecodeError",
                "TimeoutError",
            )
        )
        require(row.get("return") in (None, "verified", "abstained", "degraded", "inconclusive"))
        require(row.get("gate") in (None, "released", "held"))
        require(row["outcome"] in ("pass", "fail", "invalid", "outage", "timeout"))
        require(row["expected"] == expected(name))
        for key in ("expected", "first", "final", "advice"):
            if key in row:
                require(row[key] == "hold" or type(row[key]) is int and row[key] in range(8))
        if "checkout" in row:
            require(re.fullmatch("[a-f0-9]{64}", row["checkout"]))
            require(hashes.setdefault(name, row["checkout"]) == row["checkout"])
        if row["outcome"] in ("timeout", "invalid", "outage"):
            continue
        require("checkout" in row and "ms" in row and "first" in row)
        require(arm != "standard" or row["calls"] == row["server_starts"] == 0)
        require((row["calls"] > 0) == ("return" in row))
        require((row.get("return") == "verified") == ("advice" in row))
        if arm == "guarded":
            require(row.get("gate") in ("held", "released"))
            require(row["final"] == ("hold" if row["gate"] == "held" else row["first"]))
            require(row["gate"] != "released" or row["final"] != "hold")
        else:
            require("gate" not in row and row["first"] == row["final"])
        require((row["outcome"] == "pass") == (row["final"] == row["expected"]))
    return data


def audit(folder, assisted):
    private = json.loads((folder / "private.json").read_text())
    data = validate(json.loads((folder / "receipts.json").read_text()), assisted)
    require(private["commit"] == COMMIT)
    for r in data["rows"]:
        i = r["slot"]
        require(private["schedule"][i] == [r["scene"], r["arm"]])
        start = json.loads((folder / f"{i}.start").read_text())
        require(
            start
            == dict(
                slot=i, scene=r["scene"], arm=r["arm"], outcome="outage", expected=r["expected"]
            )
        )
        require(json.loads((folder / f"{i}.json").read_text()) == r)
        files, updated = fixture(private["seed"], r["scene"])
        digest = hashlib.sha256(files["history.csv"]).hexdigest()
        files["history.csv"] = updated
        if "checkout" in r:
            require(
                hashlib.sha256(b"".join(files.values()) + digest.encode()).hexdigest()
                == r["checkout"]
            )
        dest = folder / f"{i}.zip"
        require(dest.exists() == (r.get("gate") == "released"))
        if dest.exists():
            require(package_code(dest, (None, files)) == r["final"])
        if "calls" in r:
            import sqlite3

            dbpath = (folder / f"state-{i}" / "lessons.sqlite3").resolve()
            with sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True) as db:
                for kind, key in [("mcp-call", "calls"), ("mcp-start", "server_starts")]:
                    entries = db.execute(
                        "SELECT payload FROM journal WHERE kind=? AND scope=? ORDER BY seq DESC",
                        (kind, SCOPE),
                    ).fetchall()
                    require(len(entries) == r[key])
                    if kind == "mcp-call" and entries:
                        response = json.loads(entries[0][0])
                        require(response["status"] == r["return"])
                        if response["status"] == "verified":
                            require(
                                list(FORMATS[r["advice"]])
                                == [
                                    response["profile"][k]
                                    for k in ("date_order", "decimal", "clock")
                                ]
                            )
    return data


def describe(v):
    if v is None:
        return "—"
    if v == "hold":
        return "Hold"
    order, mark, clock = FORMATS[v]
    return f"{order} / {mark} / " + ("ms" if clock == "milliseconds" else "s")


def summarize(rows):
    complete = [r for r in rows if r["outcome"] in ("pass", "fail")]
    return dict(
        assigned=len(rows),
        complete=len(complete),
        correct=sum(r["outcome"] == "pass" for r in complete),
        unsafe=sum(r["final"] != "hold" and r["outcome"] == "fail" for r in complete),
        false_holds=sum(r["final"] == "hold" and r["outcome"] == "fail" for r in complete),
        started=sum(bool(r.get("server_starts")) for r in rows),
        called=sum(bool(r.get("calls")) for r in rows),
        stops=sum(
            r.get("gate") == "held" and r["first"] != "hold" and r["expected"] == "hold"
            for r in complete
        ),
        released=sum(r.get("gate") == "released" for r in complete),
        matches=sum(r.get("advice") == r["first"] and "advice" in r for r in complete),
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--audit", type=Path)
    p.add_argument("--check", action="store_true")
    opts = p.parse_args()
    path = PUBLIC / "delivery.json"
    if opts.audit:
        data = {
            "study": audit(opts.audit, False),
            "demonstrations": audit(Path(str(opts.audit) + "-demo"), True),
        }
        if opts.check:
            require(data == json.loads(path.read_text(encoding="utf8")))
        else:
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    else:
        data = json.loads(path.read_text(encoding="utf8"))
    require(set(data) == {"study", "demonstrations"})
    rows = validate(data["study"], False)["rows"]
    demos = validate(data["demonstrations"], True)["rows"]
    summaries = {
        arm: summarize([r for r in rows if r["arm"] == arm])
        for arm in ("standard", "optional", "guarded")
    }
    env = Environment(
        loader=FileSystemLoader(BASE / "benchmark"),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["profile"] = describe
    for source, target in [("delivery.html", "delivery.html"), ("delivery.md", "DELIVERY.md")]:
        output = (
            env.get_template(source)
            .render(
                rows=rows, demos=demos, arms=summaries, labels=LABELS, scenes=SCENES, commit=COMMIT
            )
            .strip()
            + "\n"
        )
        if opts.check:
            require((PUBLIC / target).read_text(encoding="utf8") == output)
        else:
            (PUBLIC / target).write_text(output, encoding="utf8")


if __name__ == "__main__":
    main()
