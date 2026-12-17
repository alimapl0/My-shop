# STRIKER shop backend — Python + Flask + SQLite
import hashlib
import hmac
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from database import DB_PATH, get_db, init_db

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)

init_db()


# ---------- Helpers ----------
def to_product(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "team": row["team"],
        "size": row["size"],
        "stock": row["stock"],
        "price_cents": row["price"],
        "price_usd": "$" + f"{row['price'] / 100:.2f}",
    }


def bad_request(message):
    return jsonify({"error": message}), 400


# Passwords are never saved as plain text. We save "salt:hash".
def hash_password(password):
    salt = os.urandom(16).hex()
    digest = hashlib.scrypt(str(password).encode(), salt=salt.encode(), n=16384, r=8, p=1, dklen=64)
    return salt + ":" + digest.hex()


def check_password(password, stored):
    parts = str(stored).split(":")
    if len(parts) != 2:
        return False
    salt, digest = parts
    try:
        want = bytes.fromhex(digest)
    except ValueError:
        return False
    got = hashlib.scrypt(str(password).encode(), salt=salt.encode(), n=16384, r=8, p=1, dklen=64)
    return hmac.compare_digest(want, got)


# ---------- Shop pages (HTML + CSS + JS + images) ----------
@app.route("/")
@app.route("/index.html")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    if filename.startswith("api/"):
        return jsonify({"error": "Not found"}), 404
    return send_from_directory(BASE_DIR, filename)


# ---------- API ----------
@app.get("/api/health")
def health():
    return jsonify({"ok": True, "database": DB_PATH.name})


@app.get("/api/products")
def list_products():
    search = request.args.get("search", "").strip()
    team = request.args.get("team", "").strip()

    sql = "SELECT * FROM products WHERE 1 = 1"
    params = []
    if search:
        sql += " AND (name LIKE ? OR team LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    if team:
        sql += " AND team = ?"
        params.append(team)
    sql += " ORDER BY id"

    conn = get_db()
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return jsonify([to_product(r) for r in rows])


@app.get("/api/products/<int:product_id>")
def get_product(product_id):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    finally:
        conn.close()
    if not row:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(to_product(row))


def register_user():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")

    if not name or not email or not password:
        return bad_request("name, email and password are required")
    if not re.match(r"^\S+@\S+\.\S+$", email):
        return bad_request("Email is not valid")
    if len(password) < 6:
        return bad_request("Password must have at least 6 characters")

    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hash_password(password)),
        )
        conn.commit()
        user_id = cur.lastrowid
    except Exception as err:
        if "UNIQUE" in str(err):
            return jsonify({"error": "This email is already registered"}), 409
        raise
    finally:
        conn.close()
    return jsonify({"id": user_id, "name": name, "email": email}), 201


@app.post("/api/register")
@app.post("/api/users")
def register():
    return register_user()


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    if not email or not password:
        return bad_request("Email and password are required")

    conn = get_db()
    try:
        row = conn.execute(
            "SELECT id, name, email, password FROM users WHERE email = ?", (email,)
        ).fetchone()
    finally:
        conn.close()

    if not row or not check_password(password, row["password"]):
        return jsonify({"error": "Email or password is wrong"}), 401
    return jsonify({"id": row["id"], "name": row["name"], "email": row["email"]})


@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    try:
        user_id = int(data.get("user_id"))
        product_id = int(data.get("product_id"))
        quantity = int(data.get("quantity", 1))
    except (TypeError, ValueError):
        return bad_request("user_id and product_id must be whole numbers")
    if quantity < 1:
        return bad_request("quantity must be 1 or more")

    conn = get_db()
    try:
        user = conn.execute("SELECT id, name FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            return jsonify({"error": "User not found"}), 404

        product = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not product:
            return jsonify({"error": "Product not found"}), 404
        if product["stock"] < quantity:
            return jsonify({"error": f"Only {product['stock']} left in stock"}), 409

        order_date = datetime.now(timezone.utc).isoformat()
        cur = conn.execute(
            "INSERT INTO orders (user_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?)",
            (user_id, product_id, quantity, order_date),
        )
        conn.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?", (quantity, product_id)
        )
        conn.commit()
        order_id = cur.lastrowid
    finally:
        conn.close()

    total_cents = product["price"] * quantity
    return jsonify({
        "id": order_id,
        "user_id": user_id,
        "user_name": user["name"],
        "product_id": product_id,
        "product_name": product["name"],
        "quantity": quantity,
        "total_cents": total_cents,
        "total_usd": "$" + f"{total_cents / 100:.2f}",
        "order_date": order_date,
        "stock_left": product["stock"] - quantity,
    }), 201


@app.get("/api/orders")
def list_orders():
    user_id = request.args.get("user_id")
    sql = """
        SELECT o.id, o.user_id, u.name AS user_name, o.product_id, p.name AS product_name,
               o.quantity, p.price * o.quantity AS total_cents, o.order_date
        FROM orders o
        JOIN users u ON u.id = o.user_id
        JOIN products p ON p.id = o.product_id
    """
    params = []
    if user_id:
        try:
            params.append(int(user_id))
        except ValueError:
            return bad_request("user_id must be a whole number")
        sql += " WHERE o.user_id = ?"
    sql += " ORDER BY o.id DESC"

    conn = get_db()
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    return jsonify([
        {
            "id": r["id"],
            "user_id": r["user_id"],
            "user_name": r["user_name"],
            "product_id": r["product_id"],
            "product_name": r["product_name"],
            "quantity": r["quantity"],
            "total_cents": r["total_cents"],
            "total_usd": "$" + f"{r['total_cents'] / 100:.2f}",
            "order_date": r["order_date"],
        }
        for r in rows
    ])


@app.errorhandler(404)
def not_found(err):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Not found"}), 404
    return "Not found", 404


@app.errorhandler(500)
def server_error(err):
    return jsonify({"error": "Something went wrong on the server"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "3000"))
    print(f"STRIKER shop is running at http://localhost:{port}")
    print(f"Database file: {DB_PATH}")
    app.run(host="0.0.0.0", port=port, debug=False)
