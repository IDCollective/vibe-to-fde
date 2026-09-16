"""
fetch.py - stands in for "hit three retailer websites/APIs and get today's prices."

There is no network here on purpose (this toy runs offline, deterministically,
in tests). Each "retailer" is really just a local JSON fixture under data/.
In a real version of this build, this file would be the one making HTTP
calls, and it is exactly the file an FDE would point at and ask: "what
happens when this request times out, or the site changes its HTML?"

Known gap (deliberate, see README): no retries, no timeout, no error
handling if a fixture file is missing or malformed - it will just crash.
"""

import json
from pathlib import Path


def fetch_retailer(retailer: str, data_dir: str) -> list[dict]:
    """Load one retailer's current catalog: a list of {sku, name, price}."""
    path = Path(data_dir) / f"{retailer}.json"
    with open(path, "r") as f:
        return json.load(f)
