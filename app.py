import os
import sqlite3
import secrets
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, abort, redirect, render_template, request, session, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
DB_PATH = os.environ.get("DATABASE_PATH", "simulation.db")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

DISCLAIMER = "Simulação autorizada de conscientização. Não é uma página oficial do Discord."

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campaigns (
                id TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(campaign_id) REFERENCES campaigns(id)
            )
        """)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("home.html", disclaimer=DISCLAIMER)

@app.route("/s/<campaign_id>", methods=["GET", "POST"])
def simulation(campaign_id):
    with db() as conn:
        campaign = conn.execute("SELECT id FROM campaigns WHERE id = ?", (campaign_id,)).fetchone()
        if not campaign:
            abort(404)
        conn.execute(
            "INSERT INTO events (campaign_id, event_type, created_at) VALUES (?, ?, ?)",
            (campaign_id, "visit", datetime.now(timezone.utc).isoformat())
        )
    return render_template("simulation.html", disclaimer=DISCLAIMER)

@app.route("/learn")
def learn():
    return render_template("learn.html", disclaimer=DISCLAIMER)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if not ADMIN_PASSWORD:
            flash("Configure ADMIN_PASSWORD nas variáveis de ambiente.")
        elif secrets.compare_digest(request.form.get("password", ""), ADMIN_PASSWORD):
            session["admin"] = True
            return redirect(url_for("admin"))
        else:
            flash("Senha incorreta.")
    return render_template("login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin():
    if request.method == "POST":
        label = (request.form.get("label") or "").strip()[:80]
        if not label:
            flash("Informe um nome para a campanha.")
        else:
            campaign_id = secrets.token_urlsafe(9)
            with db() as conn:
                conn.execute(
                    "INSERT INTO campaigns (id, label, created_at) VALUES (?, ?, ?)",
                    (campaign_id, label, datetime.now(timezone.utc).isoformat())
                )
            flash("Campanha criada.")
            return redirect(url_for("admin"))

    with db() as conn:
        campaigns = conn.execute("""
            SELECT c.id, c.label, c.created_at,
                   COUNT(e.id) AS visits
            FROM campaigns c
            LEFT JOIN events e ON e.campaign_id = c.id AND e.event_type = 'visit'
            GROUP BY c.id
            ORDER BY c.created_at DESC
        """).fetchall()
    return render_template("admin.html", campaigns=campaigns)

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404

@app.route("/health")
def health():
    return {"status": "ok"}

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
