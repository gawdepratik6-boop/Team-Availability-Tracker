import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "team.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        sample_users = [
            ("Pratik Gawde", "Frontend Developer", 1),
            ("Rohan Gawde", "Backend Developer", 1),
            ("Aryan Birmole", "UI/UX Designer", 0),
            ("Deepak Kushwaha", "QA Tester", 1),
            ("Krishna Nag", "Database Admin", 0),
            ("Ansh Ashwin", "Project Lead", 1),
        ]
        conn.executemany(
            "INSERT INTO users (name, role, is_available) VALUES (?, ?, ?)",
            sample_users,
        )
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def index():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
    conn.close()

    total_count = len(users)
    available_count = sum(1 for u in users if u["is_available"] == 1)
    unavailable_count = total_count - available_count

    return render_template(
        "index.html",
        users=users,
        total_count=total_count,
        available_count=available_count,
        unavailable_count=unavailable_count,
    )


@app.route("/toggle/<int:user_id>", methods=["POST"])
def toggle_availability(user_id):
    data = request.get_json(silent=True) or {}
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    if user is None:
        conn.close()
        return jsonify({"success": False, "error": "User not found"}), 404

    if "is_available" in data:
        new_status = 1 if data["is_available"] else 0
    else:
        new_status = 0 if user["is_available"] == 1 else 1

    conn.execute(
        "UPDATE users SET is_available = ? WHERE id = ?",
        (new_status, user_id),
    )
    conn.commit()

    users = conn.execute("SELECT is_available FROM users").fetchall()
    conn.close()

    available_count = sum(1 for u in users if u["is_available"] == 1)
    unavailable_count = len(users) - available_count

    return jsonify(
        {
            "success": True,
            "id": user_id,
            "is_available": bool(new_status),
            "available_count": available_count,
            "unavailable_count": unavailable_count,
        }
    )


@app.route("/add", methods=["POST"])
def add_user():
    name = request.form.get("name", "").strip()
    role = request.form.get("role", "").strip()
    if name and role:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (name, role, is_available) VALUES (?, ?, 1)",
            (name, role),
        )
        conn.commit()
        conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
