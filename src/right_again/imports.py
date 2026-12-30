"""Learn a partner's import profiles from reviewed, labeled examples.

Only the fixed parsers below may verify a profile. Never import checkout code.
"""

import csv
import hashlib
import io
import re
import tomllib
from datetime import UTC, datetime
from itertools import product
from pathlib import Path

SCOPE = "partner-import-v1"
KEYS = ("date_order", "decimal", "clock")
OPTIONS = (("DMY", "MDY"), ("comma", "point"), ("seconds", "milliseconds"))
FIELDS = ["posted", "amount", "received"]
LABELS = ["iso_date", "cents", "utc"]
LIMIT = 65536


def read(root, name):
    path = Path(root) / name
    if path.is_symlink() or path.is_junction() or not path.is_file() or path.resolve() != path:
        raise ValueError
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT or b"\0" in data:
        raise ValueError
    return data


def rows(data, fields):
    table = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if next(table, None) != fields:
        raise ValueError
    result = list(table)
    if not result or any(
        len(row) != len(fields) or any(not v or len(v) > 32 for v in row) for row in result
    ):
        raise ValueError
    return result


def parse(row, profile):
    date, amount, stamp = row[:3]
    order, separator, clock = profile
    if not re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", date):
        raise ValueError
    day = datetime.strptime(date, "%d/%m/%Y" if order == "DMY" else "%m/%d/%Y")
    mark = "," if separator == "comma" else "."
    whole, _, part = amount.partition(mark)
    if not re.fullmatch("-?[0-9]+", whole) or (
        mark in amount and not re.fullmatch("[0-9]{2}", part)
    ):
        raise ValueError
    if not re.fullmatch("[0-9]{10}" if clock == "seconds" else "[0-9]{13}", stamp):
        raise ValueError
    seconds = int(stamp) // (1 if clock == "seconds" else 1000)
    time = datetime.fromtimestamp(seconds, UTC)
    if not 2000 <= day.year < 2100 or not 2000 <= time.year < 2100:
        raise ValueError
    return [
        day.date().isoformat(),
        str(int(whole + (part or "00"))),
        time.strftime("%Y-%m-%dT%H:%M:%SZ"),
    ]


def candidates(records, labeled=False):
    valid = []
    for profile in product(*OPTIONS):
        try:
            for row in records:
                result = parse(row, profile)
                if labeled and result != row[3:]:
                    break
            else:
                valid.append(profile)
        except (ValueError, OverflowError, OSError):
            continue
    return valid


def learn(data):
    groups = {}
    for name, *row in rows(data, ["profile", *FIELDS, *LABELS]):
        if not re.fullmatch("[A-Za-z0-9_-]{1,24}", name):
            raise ValueError
        groups.setdefault(name, []).append(row)
    if len(groups) > 16:
        raise ValueError
    profiles = set()
    for records in groups.values():
        # The final distinct labeled transaction can veto, never select, a rule.
        if len({tuple(r[:3]) for r in records}) != len(records) or len(records) < 3:
            raise ValueError
        choices = candidates(records[:-1], True)
        if len(choices) != 1 or candidates(records[-1:], True) != choices:
            raise ValueError
        profiles.add(choices[0])
    return {
        "digest": hashlib.sha256(data).hexdigest(),
        "profiles": [list(p) for p in sorted(profiles)],
    }


def calibrate(store):
    previous = store.head(SCOPE)
    try:
        data = read(store.root, "history.csv")
        learned = learn(data)
        if data != read(store.root, "history.csv"):
            raise ValueError
        result = {"status": "active", **learned}
    except (ValueError, OSError, csv.Error):
        result = {"status": "suspended", "reason": "missing, ambiguous or conflicting history"}
    return store.record(
        "lesson", SCOPE, "developer", result, expected=previous["revision"] if previous else 0
    )


FILES = ("history.csv", "incoming.csv", "partner.toml")


def snapshot(store):
    return store.head(SCOPE), {name: read(store.root, name) for name in FILES}


def inspect_imports(store):
    try:
        before = snapshot(store)
        decision = inspect_snapshot(*before)
        if before == snapshot(store):
            return decision
    except (OSError, ValueError):
        pass
    return {"status": "abstained", "reason": "missing, invalid or unstable inputs"}


def inspect_snapshot(rule, files):
    if not rule or rule.get("status") != "active":
        return {"status": "abstained", "reason": "no active calibration"}
    try:
        data = [files[n] for n in FILES]
        learned = learn(data[0])
        if any(rule.get(k) != v for k, v in learned.items()):
            return {"status": "abstained", "reason": "history changed, recalibrate"}
        records = rows(data[1], FIELDS)
        if len(set(map(tuple, records))) < 2:
            raise ValueError
        choices = candidates(records)
        # An untrained but plausible interpretation is still a reason to abstain.
        if len(choices) != 1 or list(choices[0]) not in learned["profiles"]:
            return {"status": "abstained", "reason": "ambiguous, mixed or unseen batch"}
        current = tomllib.loads(data[2].decode())["import"]
        if not isinstance(current, dict) or any(
            current.get(k) not in opts for k, opts in zip(KEYS, OPTIONS, strict=True)
        ):
            raise ValueError
    except (KeyError, ValueError, OSError, csv.Error, RecursionError):
        return {"status": "abstained", "reason": "missing, invalid or unstable inputs"}
    target = dict(zip(KEYS, choices[0], strict=True))
    return {
        "status": "verified",
        "revision": rule["revision"],
        "rows": len(records),
        "profile": target,
        "changes": {k: v for k, v in target.items() if current[k] != v},
    }
