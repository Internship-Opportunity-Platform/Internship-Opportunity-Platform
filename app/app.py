"""Internship Opportunity Platform - Student Module (MVP).

Stories: IOP-7 Registration, IOP-8 Login, IOP-9 Browse,
IOP-10 Apply, IOP-11 Track application status.
"""
import os
import sqlite3
from datetime import date
from functools import wraps

from flask import (Flask, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

DATA_DIR = os.environ.get("DATA_DIR", os.path.join(os.path.dirname(__file__), "data"))
DB_PATH = os.path.join(DATA_DIR, "platform.db")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
MAX_CV_BYTES = 5 * 1024 * 1024

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-secret")
app.config["MAX_CONTENT_LENGTH"] = MAX_CV_BYTES

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    university TEXT NOT NULL,
    major TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    description TEXT NOT NULL,
    requirements TEXT NOT NULL,
    location TEXT NOT NULL,
    duration TEXT NOT NULL,
    deadline TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id),
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
    cv_file TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    applied_on TEXT NOT NULL,
    UNIQUE (student_id, opportunity_id)
);
"""

# Fake sample data only (brief: no real student data).
SAMPLE_OPPORTUNITIES = [
    ("Frontend Intern", "Demo Tech Co.", "Build web pages with the UI team.",
     "HTML, CSS, basic JavaScript", "Damascus", "3 months", "2027-03-01"),
    ("Data Analysis Intern", "Sample Analytics", "Clean and visualise business data.",
     "Excel, basic Python", "Remote", "2 months", "2027-02-15"),
    ("QA Testing Intern", "Example Software", "Write and run manual test cases.",
     "Attention to detail", "Aleppo", "6 weeks", "2026-01-01"),  # expired: hidden
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO opportunities (title, company, description, requirements,"
            " location, duration, deadline) VALUES (?, ?, ?, ?, ?, ?, ?)",
            SAMPLE_OPPORTUNITIES)
    db.commit()
    db.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "student_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    return redirect(url_for("opportunities" if "student_id" in session else "login"))


# IOP-7 Student Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fields = ["full_name", "email", "password", "university", "major"]
        data = {f: request.form.get(f, "").strip() for f in fields}
        if not all(data.values()):
            flash("All fields are required.")
            return render_template("register.html", form=data)
        db = get_db()
        if db.execute("SELECT 1 FROM students WHERE email = ?", (data["email"],)).fetchone():
            flash("This email is already registered.")
            return render_template("register.html", form=data)
        db.execute(
            "INSERT INTO students (full_name, email, password_hash, university, major)"
            " VALUES (?, ?, ?, ?, ?)",
            (data["full_name"], data["email"], generate_password_hash(data["password"]),
             data["university"], data["major"]))
        db.commit()
        flash("Account created. You can log in now.")
        return redirect(url_for("login"))
    return render_template("register.html", form={})


# IOP-8 Student Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        student = get_db().execute("SELECT * FROM students WHERE email = ?", (email,)).fetchone()
        if student is None or not check_password_hash(student["password_hash"], password):
            flash("Invalid email or password")
            return render_template("login.html", email=email)
        session.clear()
        session["student_id"] = student["id"]
        session["student_name"] = student["full_name"]
        return redirect(url_for("opportunities"))
    return render_template("login.html", email="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# IOP-9 Browse Internship Opportunities
@app.route("/opportunities")
@login_required
def opportunities():
    rows = get_db().execute(
        "SELECT * FROM opportunities WHERE deadline >= ? ORDER BY deadline",
        (date.today().isoformat(),)).fetchall()
    return render_template("opportunities.html", opportunities=rows)


@app.route("/opportunities/<int:opp_id>")
@login_required
def opportunity_detail(opp_id):
    opp = get_db().execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    if opp is None:
        return redirect(url_for("opportunities"))
    return render_template("opportunity_detail.html", opp=opp,
                           expired=opp["deadline"] < date.today().isoformat())


# IOP-10 Apply for Internship
@app.route("/opportunities/<int:opp_id>/apply", methods=["POST"])
@login_required
def apply(opp_id):
    db = get_db()
    opp = db.execute("SELECT * FROM opportunities WHERE id = ?", (opp_id,)).fetchone()
    if opp is None:
        return redirect(url_for("opportunities"))
    if opp["deadline"] < date.today().isoformat():
        flash("The deadline for this opportunity has passed.")
        return redirect(url_for("opportunity_detail", opp_id=opp_id))
    if db.execute("SELECT 1 FROM applications WHERE student_id = ? AND opportunity_id = ?",
                  (session["student_id"], opp_id)).fetchone():
        flash("You have already applied to this opportunity.")
        return redirect(url_for("opportunity_detail", opp_id=opp_id))
    cv = request.files.get("cv")
    if cv is None or cv.filename == "":
        flash("Please upload your CV.")
        return redirect(url_for("opportunity_detail", opp_id=opp_id))
    if not cv.filename.lower().endswith(".pdf"):
        flash("Only PDF files are accepted.")
        return redirect(url_for("opportunity_detail", opp_id=opp_id))
    filename = secure_filename(f"s{session['student_id']}_o{opp_id}_{cv.filename}")
    cv.save(os.path.join(UPLOAD_DIR, filename))
    db.execute(
        "INSERT INTO applications (student_id, opportunity_id, cv_file, applied_on)"
        " VALUES (?, ?, ?, ?)",
        (session["student_id"], opp_id, filename, date.today().isoformat()))
    db.commit()
    flash("Your application was submitted successfully.")
    return redirect(url_for("my_applications"))


@app.errorhandler(413)
def too_large(_e):
    flash("The CV file is larger than 5 MB.")
    return redirect(request.referrer or url_for("opportunities"))


# IOP-11 Track Application Status
@app.route("/my-applications")
@login_required
def my_applications():
    rows = get_db().execute(
        "SELECT a.status, a.applied_on, o.title, o.company FROM applications a"
        " JOIN opportunities o ON o.id = a.opportunity_id"
        " WHERE a.student_id = ? ORDER BY a.id DESC",
        (session["student_id"],)).fetchall()
    return render_template("my_applications.html", applications=rows)


@app.route("/health")
def health():
    return {"status": "ok"}


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
