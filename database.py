# STRIKER shop database — SQLite with Python's built-in sqlite3 module.
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DB_PATH", BASE_DIR / "data" / "shop.db"))

# The 6 jerseys. Prices are in cents (8999 = $89.99).
PRODUCTS = [
    {"name": "Crimson Stripes Home Kit", "price": 8999, "team": "Crimson FC", "size": "S, M, L, XL", "stock": 25},
    {"name": "Volt Strike 26/27", "price": 9499, "team": "Volt United", "size": "S, M, L, XL", "stock": 40},
    {"name": "Midnight Sash Away Kit", "price": 8499, "team": "Midnight Athletic", "size": "S, M, L, XL", "stock": 18},
    {"name": "Sky Blue Home Classic", "price": 7999, "team": "Sky City", "size": "S, M, L, XL", "stock": 30},
    {"name": "Golden Era Retro '86", "price": 9999, "team": "Retro Legends", "size": "S, M, L, XL", "stock": 12},
    {"name": "Solar Blackout Away Kit", "price": 8499, "team": "Solar FC", "size": "S, M, L, XL", "stock": 22},
]


def get_db():
    """Open the SQLite database and return the connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Create the three tables and fill products the first time."""
    conn = get_db()
    try:
        schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
        conn.executescript(schema)
        count = conn.execute("SELECT COUNT(*) AS count FROM products").fetchone()["count"]
        if count == 0:
            conn.executemany(
                "INSERT INTO products (name, price, team, size, stock) VALUES (?, ?, ?, ?, ?)",
                [
                    (p["name"], p["price"], p["team"], p["size"], p["stock"])
                    for p in PRODUCTS
                ],
            )
            conn.commit()
    finally:
        conn.close()
