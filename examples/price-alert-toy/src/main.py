#!/usr/bin/env python3
"""
main.py - entry point and scheduler stand-in for the price alert toy.

Run it with:  python3 src/main.py

What it does, in order:
  1. Load config.yaml with a hand-rolled parser (no pyyaml dependency).
  2. Open (and if needed, seed) the SQLite "last known price" table.
  3. For each configured retailer, fetch today's fixture prices.
  4. Diff each item against the last known price.
  5. For any drop >= threshold_pct, write a plain-text "email" to outbox/.
  6. Build a digest (LLM if ANTHROPIC_API_KEY is set, else a deterministic
     fallback) and write it to outbox/digest.txt too.
  7. Print a one-line summary.

This file itself is the "scheduler" in the sense that in a real deployment
it would be invoked by cron / GitHub Actions on a timer; here it just runs
once when you call it. There is no actual scheduling library involved.

Known gap (deliberate, see README): if this script crashes partway through
(step 4 for retailer B, say), retailer C is never checked and there is no
partial-run tracking, no retry, and no alerting-on-failure.
"""

import sys
import json
import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import db
import fetch
import diff
import notify
import digest


def load_config(path: str) -> dict:
    """
    Tiny, tolerant "key: value" parser for this project's flat config.yaml.
    Not a general YAML parser - just enough for this one file's schema:
    comments (#), blank lines, "key: value", and comma-separated lists.
    """
    config: dict = {}
    with open(path, "r") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if ":" not in line:
                continue
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            if "," in value:
                config[key] = [v.strip() for v in value.split(",") if v.strip()]
            elif value.replace(".", "", 1).isdigit():
                config[key] = float(value) if "." in value else int(value)
            else:
                config[key] = value
    return config


def run(config_path: str = "config.yaml") -> list[dict]:
    project_root = Path(__file__).parent.parent
    config = load_config(str(project_root / config_path))

    db_path = str(project_root / config["db_path"])
    data_dir = str(project_root / config["data_dir"])
    outbox_dir = str(project_root / config["outbox_dir"])
    threshold_pct = config["threshold_pct"]
    retailers = config["retailers"]
    if isinstance(retailers, str):
        retailers = [retailers]

    checked_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    conn = db.init_db(db_path)
    if db.is_empty(conn):
        seed_path = Path(data_dir) / "previous-prices.json"
        with open(seed_path, "r") as f:
            previous_prices = json.load(f)
        db.seed(conn, previous_prices, checked_at)
        print(f"[main] seeded {db_path} from {seed_path}")

    alerts = []
    for retailer in retailers:
        items = fetch.fetch_retailer(retailer, data_dir)
        for item in items:
            sku = item["sku"]
            name = item["name"]
            current_price = item["price"]
            last_price = db.get_last_price(conn, retailer, sku)

            if last_price is not None and diff.is_meaningful_drop(last_price, current_price, threshold_pct):
                drop_pct = diff.pct_drop(last_price, current_price)
                notify.write_email(outbox_dir, retailer, sku, name, last_price, current_price, drop_pct, checked_at)
                alerts.append({
                    "retailer": retailer,
                    "sku": sku,
                    "name": name,
                    "previous_price": last_price,
                    "current_price": current_price,
                    "drop_pct": drop_pct,
                })

            db.record_price(conn, retailer, sku, current_price, checked_at)

    digest_text = digest.build_digest(alerts)
    digest_path = Path(outbox_dir) / "digest.txt"
    digest_path.write_text(digest_text)
    print(f"[main] wrote {digest_path}")

    print(f"[main] checked {len(retailers)} retailer(s), found {len(alerts)} price drop(s) >= {threshold_pct}%")
    conn.close()
    return alerts


if __name__ == "__main__":
    run()
