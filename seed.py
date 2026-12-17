# Run with: python seed.py
# This clears all tables and puts the 6 jerseys back in products.
from database import DB_PATH, PRODUCTS, get_db, init_db

init_db()
conn = get_db()
try:
    conn.execute("PRAGMA foreign_keys = OFF;")
    conn.execute("DELETE FROM orders;")
    conn.execute("DELETE FROM users;")
    conn.execute("DELETE FROM products;")
    conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('orders', 'users', 'products');")
    conn.executemany(
        "INSERT INTO products (name, price, team, size, stock) VALUES (?, ?, ?, ?, ?)",
        [(p["name"], p["price"], p["team"], p["size"], p["stock"]) for p in PRODUCTS],
    )
    conn.commit()
    count = conn.execute("SELECT COUNT(*) AS count FROM products").fetchone()["count"]
finally:
    conn.close()

print(f"Database reset: {DB_PATH}")
print(f"Products in shop: {count}")
