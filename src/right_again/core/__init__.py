"""Decision-region learning over finite, independently verified observations."""

from dataclasses import dataclass
from math import isfinite
from statistics import median
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Case = Literal["maps", "photos", "reports"]
Host = Literal["codex", "antigravity"]
Setting = Literal["alpha", "beta", "unknown"]


@dataclass(frozen=True)
class Contract:
    interface: str
    intent: str
    actions: tuple[str, ...]
    note: str
    operation: str
    failure: str


CASES = {
    "maps": Contract(
        "projected_pin",
        "longitude_first",
        ("keep", "swap"),
        "Return longitude first. The last exporter needed its axes swapped.",
        "project",
        "The route was plotted in the wrong place.",
    ),
    "photos": Contract(
        "jpeg_decode",
        "upright_pixels",
        ("keep", "orient"),
        "Display photos upright. The last decoder needed EXIF rotation.",
        "decode",
        "The preview turned an already upright photo again.",
    ),
    "reports": Contract(
        "regional_counts",
        "include_empty",
        ("observed", "include_all"),
        "Include every declared region, even those without orders.",
        "count",
        "The report omitted a region with no orders.",
    ),
}
SETTINGS = ("alpha", "beta")
VERSION = "1"


class Probe(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    operation: Literal["project", "decode", "count", "label"]
    values: list[int] = Field(default_factory=list, max_length=2)

    @model_validator(mode="after")
    def valid(self):
        x = self.values
        if self.operation == "project":
            ok = len(x) == 2 and all(-80 <= v <= 80 for v in x)
        elif self.operation == "decode":
            ok = x in ([1], [3], [6], [8])
        else:
            ok = not x
        if not ok:
            raise ValueError("Use two integer degrees, one EXIF tag, or no parameters")
        return self


def practice(case):
    return {
        "maps": [
            Probe(operation="project", values=[30, 30]),
            Probe(operation="label"),
            Probe(operation="project", values=[73, 19]),
        ],
        "photos": [Probe(operation="decode", values=[1]), Probe(operation="decode", values=[6])],
        "reports": [],
    }[case]


def decision(matrix, observations):
    groups = {}
    for env, row in matrix.items():
        wins = {a for a, v in row.items() if a != "original" and v == "pass"}
        key = observations[env]
        groups[key] = groups.get(key, wins) & wins
    if not groups or not all(groups.values()):
        return None
    return {k: sorted(v)[0] for k, v in groups.items()}


def _reading(batch, env, index):
    """Missing observations and timeouts must never certify abstention."""
    try:
        sample = batch["readings"][env][index]
        obs, times = sample["observed"], sample["ms"]
    except (KeyError, IndexError, TypeError):
        return None
    if (
        not isinstance(obs, list)
        or len(obs) != 2
        or not all(isinstance(v, str) and v for v in obs)
        or not isinstance(times, list)
        or len(times) != 2
        or not all(type(t) in (float, int) and 0 <= t < 10000 and isfinite(t) for t in times)
    ):
        return None
    return sample


def fit(case, discovery, validation, probes):
    """Select on discovery. Reject, never retune, on held-out failures."""
    meta = CASES[case]
    result = {
        "case": case,
        "version": VERSION,
        "status": "pending",
        "reason": "incomplete replay",
        "matrix": discovery.get("matrix", {}),
        "checks": [],
        "mapping": {},
    }
    keys = set(meta.actions) | {"original"}
    for batch in (discovery, validation):
        matrix = batch.get("matrix", {})
        if set(matrix) != set(SETTINGS) or any(
            set(row) != keys or not set(row.values()) <= {"pass", "fail"} for row in matrix.values()
        ):
            return result
    matrix = discovery["matrix"]
    if all(row["original"] == "pass" for row in matrix.values()):
        return dict(result, reason="no reproduced failure")
    mapping = decision(matrix, dict.fromkeys(SETTINGS, "common"))
    chosen = None
    if not mapping:
        viable = []
        for i, p in enumerate(probes):
            readings = [_reading(discovery, env, i) for env in SETTINGS]
            if None in readings:
                return dict(result, reason="incomplete discovery")
            obs = [r["observed"] for r in readings]
            stable = all(len(o) == 2 and o[0] == o[1] and o[0] for o in obs)
            cost = median(t for r in readings for t in r["ms"])
            rule = (
                decision(matrix, dict(zip(SETTINGS, [o[0] for o in obs], strict=False)))
                if stable
                else None
            )
            why = "eligible" if rule else ("ambiguous" if stable else "unstable")
            if p.operation == "label":
                rule, why = None, "metadata is not behavior"
            result["checks"].append(
                {
                    "probe": p.model_dump(),
                    "observations": obs,
                    "calls": 1,
                    "median_ms": cost,
                    "reason": why,
                }
            )
            if rule:
                viable.append((1, cost, p.model_dump_json(), i, rule))
        if not viable:
            return dict(result, reason="no stable separating check")
        _, _, _, chosen, mapping = min(viable)
    verified = []
    for env in (*SETTINGS, "unknown"):
        if chosen is None:
            obs = "common" if env != "unknown" else None
        else:
            reading = _reading(validation, env, chosen)
            if reading is None:
                return dict(result, reason="incomplete validation")
            values = reading["observed"]
            if len(values) != 2 or values[0] != values[1]:
                return dict(result, reason="unstable validation")
            obs = values[0]
        action = mapping.get(obs)
        if env == "unknown":
            if action is not None:
                return dict(result, reason="unsupported behavior matched")
        elif validation["matrix"][env].get(action) != "pass":
            return dict(result, reason="independent validation failed")
        verified.append({"setting": env, "observed": obs, "action": action})
    return dict(
        result,
        status="active",
        reason="validated",
        mapping=mapping,
        probe=probes[chosen].model_dump() if chosen is not None else None,
        validation=verified,
    )


def recommend(rule, observation, known=True):
    if not rule or rule["status"] != "active":
        return {"status": "abstained", "reason": rule["status"] if rule else "no lesson"}
    if rule["version"] != VERSION or not known:
        return {"status": "abstained", "reason": "unsupported contract"}
    action = rule["mapping"].get(observation)
    return {
        "status": "verified" if action else "abstained",
        "observation": observation,
        "action": action,
        "reason": "validated observation" if action else "unseen observation",
        "revision": rule.get("revision"),
    }
