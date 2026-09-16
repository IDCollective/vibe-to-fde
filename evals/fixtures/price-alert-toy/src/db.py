"""
db.py - the "memory" of the price alert toy.

Stores the last price we saw for each (retailer, sku) pair in a small
SQLite table. SQLite ships with Python, so this has zero third-party
dependencies.

Known gap (deliberate, see README): no migrations, no schema versioning,
and no locking. Two processes writing to the same db file at once would
race each other. Fine for a toy that runs once from a terminal; not fine
for a real scheduled job.
"""

import sqlite3
from pathlib import Path


def init_db(db_path: str) -> sqlite3.Connection:
    """Create the prices table if it doesn't exist yet, return a connection."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS prices (
            retailer TEXT NOT NULL,
            sku TEXT NOT NULL,
            price REAL NOT NULL,
            checked_at TEXT NOT NULL,
            PRIMARY KEY (retailer, sku)
        )
        """
    )
    conn.commit()
    return conn


def is_empty(conn: sqlite3.Connection) -> bool:
    cur = conn.execute("SELECT COUNT(*) FROM prices")
    (count,) = cur.fetchone()
    return count == 0


def seed(conn: sqlite3.Connection, previous_prices: dict, checked_at: str) -> None:
    """
    Bootstrap the table from a "previous run" fixture, so the very first
    real run of this toy has something to diff against. A real deployment
    would instead just accumulate history run over run and skip this.
    """
    for retailer, skus in previous_prices.items():
        for sku, price in skus.items():
            conn.execute(
                "INSERT OR IGNORE INTO prices (retailer, sku, price, checked_at) "
                "VALUES (?, ?, ?, ?)",
                (retailer, sku, price, checked_at),
            )
    conn.commit()


def get_last_price(conn: sqlite3.Connection, retailer: str, sku: str):
    cur = conn.execute(
        "SELECT price FROM prices WHERE retailer = ? AND sku = ?",
        (retailer, sku),
    )
    row = cur.fetchone()
    return row[0] if row else None


def record_price(conn: sqlite3.Connection, retailer: str, sku: str, price: float, checked_at: str) -> None:
    conn.execute(
        """
        INSERT INTO prices (retailer, sku, price, checked_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(retailer, sku) DO UPDATE SET price = excluded.price, checked_at = excluded.checked_at
        """,
        (retailer, sku, price, checked_at),
    )
    conn.commit()
