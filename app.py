import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_PATH = "tracker.db"
ALLOWED_STATUSES = ("Applied", "Interview", "Offer", "Rejected")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Applied',
                date_applied TEXT NOT NULL,
                notes TEXT
            )
            """
        )


@app.route("/")
def index():
    init_db()
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "All").strip()

    query = "SELECT * FROM jobs WHERE 1=1"
    params = []

    if q:
        query += " AND company LIKE ?"
        params.append(f"%{q}%")
    if status in ALLOWED_STATUSES:
        query += " AND status = ?"
        params.append(status)
    else:
        status = "All"

    query += " ORDER BY id DESC"

    with get_db() as conn:
        jobs = conn.execute(query, params).fetchall()

    return render_template("index.html", jobs=jobs, q=q, status=status)


@app.route("/add", methods=["POST"])
def add_job():
    init_db()
    company = request.form.get("company", "").strip()
    role = request.form.get("role", "").strip()
    status = request.form.get("status", "Applied").strip()
    date_applied = request.form.get("date_applied") or date.today().isoformat()
    notes = request.form.get("notes", "").strip()

    if status not in ALLOWED_STATUSES:
        status = "Applied"

    if company and role:
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO jobs (company, role, status, date_applied, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (company, role, status, date_applied, notes),
            )
    return redirect(url_for("index"))


@app.route("/edit/<int:job_id>", methods=["GET", "POST"])
def edit_job(job_id):
    init_db()
    with get_db() as conn:
        if request.method == "POST":
            company = request.form.get("company", "").strip()
            role = request.form.get("role", "").strip()
            status = request.form.get("status", "Applied").strip()
            date_applied = request.form.get("date_applied") or date.today().isoformat()
            notes = request.form.get("notes", "").strip()

            if status not in ALLOWED_STATUSES:
                status = "Applied"

            if company and role:
                conn.execute(
                    """
                    UPDATE jobs
                    SET company = ?, role = ?, status = ?, date_applied = ?, notes = ?
                    WHERE id = ?
                    """,
                    (company, role, status, date_applied, notes, job_id),
                )
            return redirect(url_for("index"))

        job = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if not job:
            return redirect(url_for("index"))

    return render_template("edit.html", job=job)


@app.route("/delete/<int:job_id>", methods=["POST"])
def delete_job(job_id):
    init_db()
    with get_db() as conn:
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)