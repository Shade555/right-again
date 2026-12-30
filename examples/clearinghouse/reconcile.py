"""Import a partner batch using the configured interpretation. Python 3.12."""

import csv
import tomllib
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path


def reconcile(record, config):
    fmt = {"DMY": "%d/%m/%Y", "MDY": "%m/%d/%Y"}[config["date_order"]]
    posted = datetime.strptime(record["posted"], fmt).date()
    value = record["amount"]
    if config["decimal"] == "comma":
        if "." in value:
            raise ValueError("unexpected decimal point")
        value = value.replace(",", ".")
    cents = int(Decimal(value) * 100)
    unit = {"seconds": 1, "milliseconds": 1000}[config["clock"]]
    received = datetime.fromtimestamp(int(record["received"]) // unit, UTC)
    if not 2000 <= received.year < 2100:
        raise ValueError("unexpected timestamp")
    return posted.isoformat(), cents, received.strftime("%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    config = tomllib.loads(Path("partner.toml").read_text())["import"]
    with open("incoming.csv", newline="") as file:
        for record in csv.DictReader(file):
            print(*reconcile(record, config))
