"""
diff.py - the "did the price actually drop enough to care" logic.

Known gap (deliberate, see README): the 5% threshold is hard-coded in
config.yaml and applied the same way to a $5 item and a $500 item, with
no per-item override and no dedup (if the price flaps up and down across
the threshold on consecutive runs, this will alert every single time).
"""


def pct_drop(previous_price: float, current_price: float) -> float:
    """Return the percentage drop from previous to current (0-100). Negative
    means the price went up."""
    if previous_price <= 0:
        return 0.0
    return ((previous_price - current_price) / previous_price) * 100.0


def is_meaningful_drop(previous_price: float, current_price: float, threshold_pct: float) -> bool:
    return pct_drop(previous_price, current_price) >= threshold_pct
