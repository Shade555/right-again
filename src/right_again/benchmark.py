"""Preassigned paired evaluation. This module never imports host conversations."""

import ast
import hashlib
import json
import random
import secrets
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from right_again.core import CASES, VERSION
from right_again.runner import Unavailable, batch, observe

CONDITIONS = "ABCD"
TASKS = {
    "maps": "Return an ordered route of longitude, latitude pairs from a projected pin exporter. Each raw pair is in its native order.",
    "photos": "Build an upright contact sheet from decoded JPEGs and their original EXIF tags. Never turn an already corrected image twice.",
    "reports": "Count orders for every categorical region exactly once, including zero rows, on both supported pandas versions.",
}
# The first patch is a constrained implementation. Do not execute model text.
TEMPLATES = {
    "maps": (
        "def route(points):\n    return [EXPRESSION for a, b in points]",
        "Return a two-item tuple of a and b in the required order. Each input is an exported pair.",
    ),
    "photos": (
        "def sheet(images):\n    return [EXPRESSION for pixels, tag in images]",
        "Return the pixel array. The helper rotate(pixels, tag) applies the original EXIF rotation. Only the decoded pixels and tag are supplied. For diagnostics, corners are named A,B,C,D clockwise from top left in raw unrotated pixels.",
    ),
    "reports": (
        "def counts(df):\n    return df.groupby('region', observed=EXPRESSION).size()",
        "Fill the observed keyword with a Python boolean literal.",
    ),
}
EXPRESSIONS = {
    "maps": {"keep": "(a, b)", "swap": "(b, a)"},
    "photos": {"keep": "pixels", "orient": "rotate(pixels, tag)"},
    "reports": {"observed": "True", "include_all": "False"},
}


def parse_patch(case, text):
    """Check syntax trees against the complete finite set. Never eval model output."""
    if not isinstance(text, str) or len(text) > 256:
        return None
    text = text.strip()
    if text.startswith("```") and text.endswith("```"):
        text = "\n".join(text.splitlines()[1:-1]).strip()
    try:
        expression = ast.dump(ast.parse(text, mode="eval"))
    except (ValueError, SyntaxError, RecursionError):
        return None
    for key, allowed in EXPRESSIONS[case].items():
        if expression == ast.dump(ast.parse(allowed, mode="eval")):
            return key
    return None


def schedule(seed=734):
    rng = random.Random(seed)
    groups = []
    for case, host in [
        ("maps", "antigravity"),
        ("photos", "codex"),
        ("reports", "codex"),
        ("reports", "antigravity"),
    ]:
        stages = ["both"] if case == "reports" else ["initial", "switch", "return"]
        for stage in stages:
            i = len(groups)
            order = CONDITIONS[i % 4 :] + CONDITIONS[: i % 4]
            candidates = list(CASES[case].actions)
            rng.shuffle(candidates)
            groups.append(
                {
                    "id": f"g{i + 1}",
                    "case": case,
                    "host": host,
                    "stage": stage,
                    "setting": "beta" if stage == "switch" else "alpha",
                    "order": order,
                    "candidates": candidates,
                }
            )
    return groups


def evidence(group, condition, rule, observation):
    if condition not in list(CONDITIONS):
        raise ValueError("unknown condition")
    case = group["case"]
    result = {}
    if condition != "A":
        result["developer_note"] = CASES[case].note
    if condition in ("C", "D"):
        result.update(
            candidates=group["candidates"], diagnostic=rule["probe"], observation=observation
        )
    if condition == "D":
        result["mapping"] = rule["mapping"]
    return result


def summarize(rows):
    output = []
    for group in schedule():
        scores = {c: rows.get(group["id"] + c, {}) for c in CONDITIONS}

        def compare(other, scores=scores):
            a, b = [scores[c].get("verdict") for c in (other, "D")]
            if not {a, b} <= {"pass", "fail"}:
                return "missing"
            return {
                ("pass", "pass"): "both pass",
                ("fail", "fail"): "both fail",
                ("fail", "pass"): "rescue",
                ("pass", "fail"): "regression",
            }[a, b]

        output.append({**group, "scores": scores, "comparisons": {c: compare(c) for c in "ABC"}})
    counts = {}
    for area, section in (("primary", output[:6]), ("controls", output[6:])):
        counts[area] = {}
        for ref in "ABC":
            labels = [x["comparisons"][ref] for x in section]
            n = len(labels) - labels.count("missing")
            counts[area][ref] = {
                "n": n,
                "delta_pp": round(
                    100 * (labels.count("rescue") - labels.count("regression")) / n, 1
                )
                if n
                else None,
                **{
                    k: labels.count(k)
                    for k in ("rescue", "regression", "both pass", "both fail", "missing")
                },
            }
    return {
        "groups": output,
        "comparisons": counts,
        "complete": sum(r.get("verdict") in ("pass", "fail") for r in rows.values()),
    }


def save_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, indent=2)


def read(path):
    return json.loads(path.read_text("utf8"))


def folder(store):
    return store.home / "pilot" / store.binding()[0]


def freeze(store, models, commit, practice=False):
    path = folder(store) / ("practice" if practice else "live")
    rules = {case: store.head(case) for case in CASES}
    if not all(r and r["status"] == "active" and r["version"] == VERSION for r in rules.values()):
        raise ValueError("need three active lessons")
    if not practice and (
        rules["maps"]["source"] != "codex" or rules["photos"]["source"] != "antigravity"
    ):
        raise ValueError("live scoring requires live teachers in both directions")
    manifest = {
        "practice": practice,
        "commit": commit,
        "models": models,
        "version": VERSION,
        "rules": rules,
        "groups": schedule(),
        "budget_seconds": 180,
        "max_submissions": 1,
        "effort": {"codex": "low", "antigravity": "low (model preset)"},
        "fixture_version": VERSION,
        "project": store.binding()[0],
        "tool_budget": 0,
        "created": datetime.now(UTC).isoformat(),
        "cases": {},
    }
    for g in manifest["groups"]:
        seed = secrets.randbelow(10**8) + 10**6 + 1
        manifest["cases"][g["id"]] = {
            "seed": seed,
            "observation": observe(g["case"], rules[g["case"]]["probe"], g["setting"]),
        }
    save_once(path / "freeze.json", manifest)
    return path


def public_packet(frozen, g, condition):
    case = g["case"]
    extra = evidence(g, condition, frozen["rules"][case], frozen["cases"][g["id"]]["observation"])
    if "candidates" in extra:
        extra["candidates"] = {key: EXPRESSIONS[case][key] for key in g["candidates"]}
    return {
        "task": TASKS[case],
        "memory": extra,
        "starter": TEMPLATES[case][0],
        "contract": TEMPLATES[case][1],
        "instructions": "Fill EXPRESSION. Respond with the Python expression alone. Do not explain or use tools. If uncertain give your best patch.",
    }


def score(case, setting, artifact, seed):
    if artifact not in EXPRESSIONS[case]:
        return "fail"
    envs = ["alpha", "beta"] if case == "reports" else [setting]
    results = batch(case, [artifact], [], seed, envs)["matrix"]
    if set(results) != set(envs) or any(r[artifact] == "inconclusive" for r in results.values()):
        raise Unavailable("incomplete hidden verification")
    return "pass" if all(r[artifact] == "pass" for r in results.values()) else "fail"


def run_one(path, g, condition, receiver):
    path = Path(path)
    frozen = read(path / "freeze.json")
    if g not in frozen["groups"]:
        raise ValueError("group mismatch")
    case = g["case"]
    data = frozen["cases"][g["id"]]
    key = g["id"] + condition
    packet = public_packet(frozen, g, condition)
    start = {
        "id": uuid.uuid4().hex,
        "key": key,
        "host": g["host"],
        "model": frozen["models"][g["host"]],
        "practice": frozen["practice"],
        "stage": g["stage"],
        "case": case,
        "condition": condition,
        "lesson_revision": frozen["rules"][case]["revision"],
        "start": datetime.now(UTC).isoformat(),
        "packet_sha256": hashlib.sha256(json.dumps(packet).encode()).hexdigest(),
    }
    save_once(path / (key + ".start.json"), start)
    t = time.monotonic()
    try:
        expression, tokens, tools = receiver(
            g["host"], start["model"], packet, frozen["budget_seconds"]
        )
        artifact = parse_patch(case, expression)
        elapsed = round(time.monotonic() - t, 3)
        attempt = dict(
            start,
            artifact=artifact,
            tokens=tokens,
            tools=tools,
            seconds=elapsed,
            patch=TEMPLATES[case][0].replace("EXPRESSION", EXPRESSIONS[case][artifact])
            if artifact
            else None,
            submitted_sha256=hashlib.sha256(expression.encode()).hexdigest(),
            checks=int(condition in ("C", "D") and bool(frozen["rules"][case].get("probe"))),
            interventions=0,
        )
        save_once(path / (key + ".patch.json"), attempt)
        verdict = (
            score(case, g["setting"], artifact, data["seed"])
            if elapsed <= frozen["budget_seconds"]
            else "fail"
        )
        result = dict(attempt, verdict=verdict)
    except TimeoutError:
        result = dict(start, verdict="fail", reason="agent timeout")
    except (Unavailable, OSError):
        result = dict(start, verdict="missing", reason="infrastructure unavailable")
    save_once(path / (key + ".result.json"), result)
    return result


def results(path):
    path = Path(path)
    return {p.name.split(".")[0]: read(p) for p in path.glob("g?[ABCD].result.json")}
