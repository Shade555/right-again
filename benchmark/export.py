"""Audit all private receipts and export an allowlisted, reproducible scorecard."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import median

from right_again.benchmark import (
    CONDITIONS,
    EXPRESSIONS,
    TEMPLATES,
    folder,
    public_packet,
    read,
    results,
    schedule,
    score,
    summarize,
)
from right_again.storage import Store


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit(source, recheck=False):
    frozen = read(source / "freeze.json")
    require(not frozen["practice"] and frozen["groups"] == schedule(), "invalid protocol")
    rows = results(source)
    require(len(rows) == 32, "pilot not complete")
    seen = set()
    for group in frozen["groups"]:
        gid = group["id"]
        case = group["case"]
        packets = {k: public_packet(frozen, group, k) for k in CONDITIONS}
        for condition in CONDITIONS:
            key = gid + condition
            row = rows[key]
            require(row["id"] not in seen and row["key"] == key, key)
            seen.add(row["id"])
            start = read(source / (key + ".start.json"))
            submitted = read(source / (key + ".patch.json"))
            require(start.items() <= submitted.items() <= row.items(), key + " receipt mismatch")
            require(
                not row["practice"]
                and row["condition"] == condition
                and row["case"] == case
                and row["host"] == group["host"]
                and row["model"] == frozen["models"][group["host"]],
                key + " model or group mismatch",
            )
            require(
                row["packet_sha256"]
                == hashlib.sha256(json.dumps(packets[condition]).encode()).hexdigest(),
                key + " packet mismatch",
            )
            artifact = row["artifact"]
            require(
                row["patch"]
                == (
                    TEMPLATES[case][0].replace("EXPRESSION", EXPRESSIONS[case][artifact])
                    if artifact
                    else None
                ),
                key + " patch mismatch",
            )
            require(row["verdict"] in ("pass", "fail"), key + " missing verdict")
            if recheck:
                verdict = score(case, group["setting"], artifact, frozen["cases"][gid]["seed"])
                require(verdict == row["verdict"], key + " verdict did not reproduce")
        require(
            packets["D"]["memory"].pop("mapping") and packets["D"] == packets["C"], gid + " leakage"
        )
    fields = "key host model stage case condition lesson_revision start artifact tokens tools seconds patch checks interventions verdict packet_sha256 submitted_sha256".split()
    clean = {k: {name: rows[k].get(name) for name in fields} for k in sorted(rows)}
    lessons = {
        case: {k: r[k] for k in ("source", "revision", "matrix", "mapping", "probe", "elapsed_ms")}
        for case, r in frozen["rules"].items()
    }
    return {
        "revision": frozen["commit"],
        "created": frozen["created"],
        "models": frozen["models"],
        "effort": frozen["effort"],
        "budget_seconds": frozen["budget_seconds"],
        "lessons": lessons,
        "runs": clean,
        "comparisons": summarize(clean)["comparisons"],
    }


def markdown(report):
    rows = report["runs"]
    summary = summarize(rows)
    lines = [
        "# Right Again · Pilot results",
        "",
        f"32 live, one-response sessions at [the frozen revision](https://github.com/Shade555/right-again/tree/{report['revision']}). "
        + "The test measures a constrained edit. It cannot establish a general advantage on open-ended coding tasks.",
        "",
        "A has no memory. B receives the developer note. C adds candidates and a raw observation. D adds the verified mapping.",
        "",
        "| Group | Receiver | A | B | C | D | D versus C |",
        "|---|---|---|---|---|---|---|",
    ]
    for g in summary["groups"]:
        cells = " | ".join(g["scores"][k]["verdict"] for k in CONDITIONS)
        lines.append(
            f"| {g['case']} · {g['stage']} | {g['host']} | {cells} | {g['comparisons']['C']} |"
        )
    lines.extend(
        [
            "",
            "## Paired comparisons",
            "",
            "| Stratum | Baseline | Pairs | Rescues | Regressions | Both pass | Both fail | Change (pp) |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for area, values in summary["comparisons"].items():
        for key, v in values.items():
            lines.append(
                f"| {area} | {key} | {v['n']} | {v['rescue']} | {v['regression']} | {v['both pass']} | {v['both fail']} | {v['delta_pp']} |"
            )
    lines.extend(
        [
            "",
            "## Cost and coverage",
            "",
            "| Client | Condition | Sessions | Median wall time (s) | Reported tokens | Available counts |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for host in ("codex", "antigravity"):
        for cond in CONDITIONS:
            sample = [r for r in rows.values() if r["host"] == host and r["condition"] == cond]
            tokens = [r["tokens"] for r in sample if r["tokens"] is not None]
            lines.append(
                f"| {host} | {cond} | {len(sample)} | {median(r['seconds'] for r in sample):.2f} | {sum(tokens) if tokens else 'unavailable'} | {len(tokens)} |"
            )
    invalid = [k for k, v in rows.items() if v["artifact"] is None]
    lines.extend(
        [
            "",
            "Patches outside the accepted syntax count as failures. Sessions with no recognized expression were "
            + (", ".join(invalid) or "absent")
            + ". Raw replies were discarded, so the reason for each unrecognized expression is unknown.",
            "",
            "Each scored task used one response and no human intervention. No external tools were requested. Codex reported tool counts. Antigravity exposed turns and token totals but no separate tool count. Provider totals use different accounting. Wall time excludes hidden scoring and the shared diagnostic.",
            "",
            "Verifier time when training the three lessons, excluding assistant and network time",
            "",
        ]
    )
    for case, entry in report["lessons"].items():
        lines.append(f"- {case} · {entry['elapsed_ms'] / 1000:.3f} seconds · {entry['source']}")
    lines.extend(
        [
            "",
            "See [the complete sanitized ledger](pilot.json) and [protocol](../benchmark/PROTOCOL.md).",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("destination", type=Path)
    p.add_argument("--recheck", action="store_true")
    opts = p.parse_args()
    report = audit(folder(Store()) / "live", opts.recheck)
    opts.destination.mkdir(exist_ok=True, parents=True)
    (opts.destination / "pilot.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )
    (opts.destination / "RESULTS.md").write_text(markdown(report), encoding="utf8")
    print("32 private receipts reconciled. Review the sanitized export before publishing.")
