
import os
import secrets
import sqlite3
import hashlib
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

APP_NAME = "GROUP GBCZ"

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
DB_PATH = os.environ.get("GBCZ_DB", "group_gbcz.sqlite3")

ADMIN_USER = os.environ.get("GBCZ_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("GBCZ_ADMIN_PASSWORD")
SECRET_KEY = os.environ.get("GBCZ_SECRET_KEY")

if not ADMIN_PASSWORD or not SECRET_KEY:
    raise RuntimeError(
        "Nastavte GBCZ_ADMIN_PASSWORD a GBCZ_SECRET_KEY."
    )

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://"
)

app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER"))
)


def db():
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row

        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)

        return psycopg.connect(url, row_factory=dict_row)

    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def execute(con, query, params=()):
    if DATABASE_URL:
        query = query.replace("?", "%s")

    return con.execute(query, params)


def init_db():
    with db() as con:
        if DATABASE_URL:
            execute(con, """
                CREATE TABLE IF NOT EXISTS members (
                    id BIGSERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    token_hash TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                )
            """)

            execute(con, """
                CREATE TABLE IF NOT EXISTS reports (
                    id BIGSERIAL PRIMARY KEY,
                    member_id BIGINT NOT NULL
                        REFERENCES members(id),
                    status TEXT NOT NULL,
                    pc_name TEXT NOT NULL,
                    os_name TEXT NOT NULL,
                    note TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
        else:
            execute(con, """
                CREATE TABLE IF NOT EXISTS members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    token_hash TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                )
            """)

            execute(con, """
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    pc_name TEXT NOT NULL,
                    os_name TEXT NOT NULL,
                    note TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(member_id) REFERENCES members(id)
                )
            """)


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def token_digest(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(24)

    return session["_csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("_csrf", "")
        expected = session.get("_csrf", "")

        if (
            not sent
            or not expected
            or not secrets.compare_digest(sent, expected)
        ):
            abort(400, "Neplatný bezpečnostní token. Obnovte stránku.")


def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))

        return fn(*args, **kwargs)

    return wrapped


@app.route("/")
def index():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            secrets.compare_digest(username, ADMIN_USER)
            and secrets.compare_digest(password, ADMIN_PASSWORD)
        ):
            session.clear()
            session["admin_logged_in"] = True

            return redirect(url_for("dashboard"))

        flash("Nesprávné přihlašovací údaje.", "error")

    return render_template("login.html", title=APP_NAME)


@app.post("/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@admin_required
def dashboard():
    with db() as con:
        members = execute(con, """
            SELECT m.id, m.name, m.created_at,
                   r.status, r.pc_name, r.os_name,
                   r.note, r.created_at AS report_at
            FROM members m
            LEFT JOIN reports r ON r.id = (
                SELECT id
                FROM reports
                WHERE member_id=m.id
                ORDER BY id DESC
                LIMIT 1
            )
            ORDER BY lower(m.name)
        """).fetchall()

        recent = execute(con, """
            SELECT r.*, m.name AS member_name
            FROM reports r
            JOIN members m ON m.id=r.member_id
            ORDER BY r.id DESC
            LIMIT 20
        """).fetchall()

    cutoff = datetime.now(timezone.utc) - timedelta(minutes=5)

    rows = []
    online_count = 0

    for m in members:
        is_online = False

        if m["report_at"]:
            try:
                report_time = datetime.fromisoformat(m["report_at"])

                if report_time.tzinfo is None:
                    report_time = report_time.replace(
                        tzinfo=timezone.utc
                    )

                is_online = report_time >= cutoff

            except (ValueError, TypeError):
                pass

        online_count += int(is_online)

        rows.append({
            "member": m,
            "online": is_online
        })

    return render_template(
        "dashboard.html",
        title=APP_NAME,
        rows=rows,
        online_count=online_count,
        recent=recent
    )


@app.post("/members/create")
@admin_required
def create_member():
    name = request.form.get("name", "").strip()

    if not name or len(name) > 60:
        flash("Zadejte jméno člena (1–60 znaků).", "error")
        return redirect(url_for("dashboard"))

    token = secrets.token_urlsafe(32)

    with db() as con:
        execute(
            con,
            """
            INSERT INTO members(name, token_hash, created_at)
            VALUES (?, ?, ?)
            """,
            (name, token_digest(token), now_iso())
        )

    session["new_member_link"] = url_for(
        "member_report",
        token=token,
        _external=True
    )

    session["new_member_name"] = name

    return redirect(url_for("new_member_link"))


@app.post("/members/<int:member_id>/delete")
@admin_required
def delete_member(member_id):
    with db() as con:
        member = execute(
            con,
            "SELECT id FROM members WHERE id=?",
            (member_id,)
        ).fetchone()

        if not member:
            flash("Člen nebyl nalezen.", "error")
            return redirect(url_for("dashboard"))

        execute(
            con,
            "DELETE FROM reports WHERE member_id=?",
            (member_id,)
        )

        execute(
            con,
            "DELETE FROM members WHERE id=?",
            (member_id,)
        )

    flash("Člen byl odebrán.", "success")

    return redirect(url_for("dashboard"))


@app.route("/member-link")
@admin_required
def new_member_link():
    link = session.pop("new_member_link", None)
    name = session.pop("new_member_name", "člen")

    if not link:
        return redirect(url_for("dashboard"))

    return render_template(
        "member_link.html",
        title=APP_NAME,
        link=link,
        name=name
    )


@app.route("/report/<token>", methods=["GET", "POST"])
def member_report(token):
    with db() as con:
        member = execute(
            con,
            "SELECT id, name FROM members WHERE token_hash=?",
            (token_digest(token),)
        ).fetchone()

    if not member:
        abort(404)

    if request.method == "POST":
        status = request.form.get("status", "Pracuji")

        if status not in (
            "Pracuji",
            "Přestávka",
            "Nedostupný"
        ):
            abort(400)

        pc_name = request.form.get("pc_name", "").strip()[:80]
        os_name = request.form.get("os_name", "").strip()[:80]
        note = request.form.get("note", "").strip()[:500]

        with db() as con:
            execute(
                con,
                """
                INSERT INTO reports(
                    member_id, status, pc_name,
                    os_name, note, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    member["id"],
                    status,
                    pc_name,
                    os_name,
                    note,
                    now_iso()
                )
            )

        flash("Report byl odeslán.", "success")

    return render_template(
        "report.html",
        title=APP_NAME,
        member=member
    )


@app.errorhandler(400)
def bad_request(err):
    return render_template(
        "error.html",
        title=APP_NAME,
        code=400,
        message=getattr(
            err,
            "description",
            "Neplatný požadavek."
        )
    ), 400


@app.errorhandler(404)
def not_found(err):
    return render_template(
        "error.html",
        title=APP_NAME,
        code=404,
        message="Stránka nebo členský odkaz nebyl nalezen."
    ), 404


init_db()
