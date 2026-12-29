"""Run only the installed, allowlisted fixture worker in a clean process."""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from right_again.core import CASES, SETTINGS, fit


def interpreter(case, env):
    if case != "reports":
        return Path(sys.executable)
    base = Path(os.environ.get("RIGHT_AGAIN_EXAMPLES", Path(sys.prefix).parent / "examples"))
    return (
        base
        / ("pandas2" if env == "alpha" else "pandas3")
        / ".venv"
        / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    )


class Unavailable(RuntimeError):
    pass


def batch(case, actions, probes, seed=0, settings=SETTINGS, limit=60):
    spec = CASES[case]
    if not set(actions) <= set(spec.actions) | {"original"} or not set(settings) <= set(
        SETTINGS
    ) | {"unknown"}:
        raise ValueError("unknown action or environment")
    if len(probes) > 5 or any(p.operation not in (spec.operation, "label") for p in probes):
        raise ValueError("invalid diagnostic or budget exceeded")
    result = {"matrix": {}, "readings": {}}
    start = time.monotonic()
    groups = (
        [[env] for env in settings if env != "unknown"] if case == "reports" else [list(settings)]
    )
    for group in groups:
        args = {
            "case": case,
            "settings": group,
            "seed": seed,
            "actions": actions,
            "probes": [p.model_dump() for p in probes],
        }
        env = {
            k: os.environ[k]
            for k in ["SYSTEMROOT", "WINDIR", "TEMP", "TMP", "SystemRoot"]
            if k in os.environ
        }
        env.update(PROJ_NETWORK="OFF", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        budget = min(limit, 10) if not actions else limit
        try:
            with tempfile.TemporaryDirectory() as tmp:
                proc = subprocess.run(
                    [
                        str(interpreter(case, group[0])),
                        "-I",
                        str(Path(__file__).with_name("worker.py")),
                    ],
                    input=json.dumps(args),
                    capture_output=True,
                    text=True,
                    env=env,
                    cwd=tmp,
                    timeout=max(0.001, budget - (time.monotonic() - start)),
                )
            if proc.returncode:
                raise Unavailable("fixture failed or dependency missing")
            data = json.loads(proc.stdout)
            for key in ("matrix", "readings"):
                result[key].update(data[key])
        except subprocess.TimeoutExpired as exc:
            raise Unavailable("fixture timeout") from exc
        except (OSError, ValueError, KeyError) as exc:
            raise Unavailable("fixture unavailable") from exc
    result["elapsed_ms"] = round(1000 * (time.monotonic() - start), 2)
    return result


def learn(case, probes, seed):
    actions = ["original", *CASES[case].actions]
    discovery = batch(case, actions, [], 0)
    # Try a common repair before incurring any diagnostic cost.
    if any(all(r[a] == "pass" for r in discovery["matrix"].values()) for a in CASES[case].actions):
        probes = []
    if probes:
        readings = batch(case, [], probes, 0)
        discovery["readings"] = readings["readings"]
        discovery["elapsed_ms"] += readings["elapsed_ms"]
    validation = batch(case, actions, probes, seed, (*SETTINGS, "unknown"))
    rule = fit(case, discovery, validation, probes)
    rule.update(
        validation_seed=seed,
        elapsed_ms=round(discovery["elapsed_ms"] + validation["elapsed_ms"], 2),
    )
    return rule


def observe(case, probe, setting):
    if not probe:
        return "common"
    from right_again.core import Probe

    readings = batch(case, [], [Probe(**probe)], 17, [setting])["readings"][setting][0]["observed"]
    return readings[0] if readings[0] == readings[1] else None
