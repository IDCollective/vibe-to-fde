#!/usr/bin/env python3
"""
check_readings.py - the entire cron-only fixture.

Reads readings.csv, and for every row whose value is above the threshold
in config.json, prints a line. That's it. No LLM, no agent, no loop that
reasons about anything: just a threshold check over rows in a file. This
is meant to stand in for a script a real cron job would call on a timer.

Known gap (deliberate, see README): no retry, no logging, no handling of
a missing or malformed CSV column.
"""

import csv
import json
from pathlib import Path


def load_config(path: str) -> dict:
    with open(path, "r") as f:
        return json.load(f)


def check(config_path: str = "config.json") -> list[dict]:
    project_root = Path(__file__).parent
    config = load_config(str(project_root / config_path))

    csv_path = project_root / config["csv_path"]
    threshold = config["threshold"]

    over_threshold = []
    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            value = float(row["value"])
            if value > threshold:
                over_threshold.append({"sensor": row["sensor"], "value": value})
                print(f"[alert] {row['sensor']} is at {value}, above threshold {threshold}")

    print(f"[check_readings] checked all rows, {len(over_threshold)} over threshold {threshold}")
    return over_threshold


if __name__ == "__main__":
    check()
