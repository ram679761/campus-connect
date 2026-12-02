from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path
import os

app = Flask(__name__)
# Vercel's filesystem is read-only except /tmp (data there is temporary)
DB = Path("/tmp/campusconnect.db") if os.environ.get("VERCEL") else Path(__file__).with_name("campusconnect.db")

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL UNIQUE,
            attended INTEGER NOT NULL DEFAULT 0,
            conducted INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            spent_on TEXT NOT NULL DEFAULT (date('now'))
        );
        """)
        if con.execute("SELECT COUNT(*) FROM attendance").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO attendance(subject, attended, conducted) VALUES (?, ?, ?)",
                [("DBMS", 28, 32), ("Python", 30, 34), ("Mathematics", 25, 30), ("Scripting", 18, 20)]
            )
        if con.execute("SELECT COUNT(*) FROM assignments").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO assignments(title, subject, due_date, completed) VALUES (?, ?, ?, ?)",
                [
                    ("SQL joins practice", "DBMS", "2026-12-03", 0),
                    ("Flask mini project", "Scripting", "2026-12-05", 0),
                    ("Python file handling", "Python", "2026-12-01", 1)
                ]
            )
        if con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO expenses(title, category, amount, spent_on) VALUES (?, ?, ?, ?)",
                [("Lunch", "Food", 80, "2026-12-01"), ("Bus pass", "Travel", 150, "2026-12-01"),
                 ("Notebook", "Study", 60, "2026-11-29")]
            )

init_db()  # create tables + sample data on startup (needed on Vercel)

@app.route("/")
def home():
    return render_template("index.html")

@app.get("/api/dashboard")
def dashboard():
    with db() as con:
        attendance = con.execute("SELECT SUM(attended) a, SUM(conducted) c FROM attendance").fetchone()
        pending = con.execute("SELECT COUNT(*) FROM assignments WHERE completed=0").fetchone()[0]
        expenses = con.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
        events = [
            {"name": "TechNova 2026", "date": "Dec 04", "tag": "Technical"},
            {"name": "Campus Connect Meetup", "date": "Dec 08", "tag": "Community"},
            {"name": "CodeSprint Challenge", "date": "Dec 12", "tag": "Competition"}
        ]
    pct = round((attendance["a"] or 0) * 100 / attendance["c"], 1) if attendance["c"] else 0
    return jsonify({"attendance": pct, "pending": pending, "expenses": expenses, "events": events})

@app.get("/api/attendance")
def get_attendance():
    with db() as con:
        rows = con.execute("SELECT * FROM attendance ORDER BY subject").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/attendance")
def update_attendance():
    data = request.get_json()
    subject = data.get("subject", "").strip()
    attended = int(data.get("attended", 0))
    conducted = int(data.get("conducted", 0))
    if not subject or attended < 0 or conducted < 0 or attended > conducted:
        return jsonify({"error": "Enter a subject and valid class counts (attended cannot exceed conducted)."}), 400
    with db() as con:
        con.execute("""INSERT INTO attendance(subject, attended, conducted) VALUES (?, ?, ?)
                    ON CONFLICT(subject) DO UPDATE SET attended=excluded.attended, conducted=excluded.conducted""",
                    (subject, attended, conducted))
    return jsonify({"ok": True})

@app.get("/api/assignments")
def get_assignments():
    with db() as con:
        rows = con.execute("SELECT * FROM assignments ORDER BY completed, due_date").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/assignments")
def add_assignment():
    data = request.get_json()
    title, subject, due = (data.get("title","").strip(), data.get("subject","").strip(), data.get("due_date",""))
    if not title or not subject or not due:
        return jsonify({"error": "Please fill in all assignment fields."}), 400
    with db() as con:
        con.execute("INSERT INTO assignments(title,subject,due_date) VALUES (?,?,?)", (title,subject,due))
    return jsonify({"ok": True})

@app.patch("/api/assignments/<int:item_id>")
def complete_assignment(item_id):
    with db() as con:
        con.execute("UPDATE assignments SET completed=1-completed WHERE id=?", (item_id,))
    return jsonify({"ok": True})

@app.get("/api/expenses")
def get_expenses():
    with db() as con:
        rows = con.execute("SELECT * FROM expenses ORDER BY spent_on DESC, id DESC").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/expenses")
def add_expense():
    data = request.get_json()
    title, category = data.get("title","").strip(), data.get("category","Food")
    try:
        amount = float(data.get("amount", 0))
    except (TypeError, ValueError):
        amount = 0
    if not title or amount <= 0:
        return jsonify({"error": "Enter an expense name and an amount greater than zero."}), 400
    with db() as con:
        con.execute("INSERT INTO expenses(title,category,amount) VALUES (?,?,?)", (title,category,amount))
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True)
