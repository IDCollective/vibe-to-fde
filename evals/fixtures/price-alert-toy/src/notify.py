"""
notify.py - turns a price drop into a plain-text "email" file.

There's no real email sending here (no SMTP, no API key) - it just writes
a .txt file into outbox/ that looks like an email, and also prints a line
to stdout. That is enough to prove the notification step works without
needing network access or credentials.

Known gap (deliberate, see README): no real delivery (SMTP/Twilio/Slack),
no delivery confirmation, and no dedup - if you ran this twice against the
same drop, it would happily write two near-identical "emails".
"""

from pathlib import Path


def write_email(outbox_dir: str, retailer: str, sku: str, name: str,
                 previous_price: float, current_price: float, drop_pct: float,
                 checked_at: str) -> Path:
    Path(outbox_dir).mkdir(parents=True, exist_ok=True)
    filename = f"alert-{retailer}-{sku}-{checked_at.replace(':', '').replace('-', '')}.txt"
    path = Path(outbox_dir) / filename

    body = (
        f"To: you@example.com\n"
        f"From: price-alert-toy@localhost\n"
        f"Subject: Price drop: {name} is now ${current_price:.2f}\n"
        f"\n"
        f"{name} at {retailer} dropped from ${previous_price:.2f} to "
        f"${current_price:.2f} ({drop_pct:.1f}% off).\n"
        f"Checked at: {checked_at}\n"
    )
    path.write_text(body)
    print(f"[notify] wrote {path}")
    return path
