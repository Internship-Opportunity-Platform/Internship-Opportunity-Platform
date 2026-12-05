"""Internship Opportunity Platform - Student and Admin Modules (MVP).

Stories: IOP-7 Registration, IOP-8 Login, IOP-9 Browse,
IOP-10 Apply, IOP-11 Track application status.
"""
import os
import csv
import io
import secrets
import sqlite3
from datetime import date
from functools import wraps

from flask import (Flask, flash, g, redirect, render_template, request,
                   session, url_for, abort, Response)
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
    if "active" not in {row[1] for row in db.execute("PRAGMA table_info(students)")}:
        db.execute("ALTER TABLE students ADD COLUMN active INTEGER NOT NULL DEFAULT 1")
    db.execute("""CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1)""")
    if db.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO opportunities (title, company, description, requirements,"
            " location, duration, deadline) VALUES (?, ?, ?, ?, ?, ?, ?)",
            SAMPLE_OPPORTUNITIES)
    db.execute("INSERT OR IGNORE INTO companies (name) SELECT DISTINCT company FROM opportunities")
    db.commit()
    db.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "student_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        student = get_db().execute("SELECT active FROM students WHERE id = ?", (session["student_id"],)).fetchone()
        if student is None or not student["active"]:
            session.clear()
            flash("Your account is inactive. Contact the training office.")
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
        if student is None or not student["active"] or not check_password_hash(student["password_hash"], password):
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
        "SELECT * FROM opportunities WHERE deadline >= ? AND company IN (SELECT name FROM companies WHERE active = 1) ORDER BY deadline",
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
    company = db.execute("SELECT active FROM companies WHERE name = ?", (opp["company"],)).fetchone()
    if company is None or not company["active"]:
        flash("This company is currently inactive.")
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



# Member 3: Training Office Administration
APPLICATION_STATUSES = ("Pending", "Accepted", "Rejected")


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        if request.method == "POST":
            token = request.form.get("csrf_token", "")
            if not token or not secrets.compare_digest(token, session.get("csrf_token", "")):
                abort(400)
        return view(*args, **kwargs)
    return wrapped


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    session.setdefault("csrf_token", secrets.token_hex(32))
    configured = bool(os.environ.get("ADMIN_EMAIL") and os.environ.get("ADMIN_PASSWORD"))
    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf_token", ""), session["csrf_token"]):
            abort(400)
        if configured and secrets.compare_digest(request.form.get("email", ""), os.environ["ADMIN_EMAIL"]) and secrets.compare_digest(request.form.get("password", ""), os.environ["ADMIN_PASSWORD"]):
            session.clear()
            session.update(admin=True, csrf_token=secrets.token_hex(32))
            return redirect(url_for("admin_dashboard"))
        flash("Invalid administrator credentials." if configured else "Administrator access is not configured. Set ADMIN_EMAIL and ADMIN_PASSWORD.")
    return render_template("admin/login.html", configured=configured)


@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    counts = {table: db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
              for table in ("students", "companies", "opportunities", "applications")}
    statuses = db.execute("SELECT status, COUNT(*) AS total FROM applications GROUP BY status").fetchall()
    return render_template("admin/dashboard.html", counts=counts, statuses=statuses)


@app.route("/admin/students")
@admin_required
def admin_students():
    q = request.args.get("q", "").strip()
    rows = get_db().execute("SELECT id, full_name, email, university, major, active FROM students WHERE full_name LIKE ? OR email LIKE ? ORDER BY id DESC", (f"%{q}%", f"%{q}%")).fetchall()
    return render_template("admin/students.html", rows=rows, q=q)


@app.route("/admin/students/<int:student_id>/toggle", methods=["POST"])
@admin_required
def admin_toggle_student(student_id):
    db = get_db()
    if not db.execute("SELECT id FROM students WHERE id = ?", (student_id,)).fetchone():
        abort(404)
    db.execute("UPDATE students SET active = 1 - active WHERE id = ?", (student_id,))
    db.commit()
    flash("Student account updated.")
    return redirect(url_for("admin_students"))


@app.route("/admin/companies", methods=["GET", "POST"])
@admin_required
def admin_companies():
    db = get_db()
    if request.method == "POST":
        name, email = request.form.get("name", "").strip(), request.form.get("email", "").strip()
        if not name or not email or "@" not in email:
            flash("Enter a company name and valid contact email.")
        else:
            try:
                db.execute("INSERT INTO companies (name, email) VALUES (?, ?)", (name, email))
                db.commit()
                flash("Company added.")
            except sqlite3.IntegrityError:
                flash("This company already exists.")
        return redirect(url_for("admin_companies"))
    rows = db.execute("SELECT c.*, (SELECT COUNT(*) FROM opportunities o WHERE o.company = c.name) AS opportunities FROM companies c ORDER BY c.name").fetchall()
    return render_template("admin/companies.html", rows=rows)


@app.route("/admin/companies/<int:company_id>/toggle", methods=["POST"])
@admin_required
def admin_toggle_company(company_id):
    db = get_db()
    if not db.execute("SELECT id FROM companies WHERE id = ?", (company_id,)).fetchone():
        abort(404)
    db.execute("UPDATE companies SET active = 1 - active WHERE id = ?", (company_id,))
    db.commit()
    flash("Company updated. Inactive companies cannot receive new applications.")
    return redirect(url_for("admin_companies"))


@app.route("/admin/applications")
@admin_required
def admin_applications():
    status = request.args.get("status", "")
    if status and status not in APPLICATION_STATUSES:
        abort(400)
    rows = get_db().execute("""SELECT a.id, s.full_name, o.title, o.company, a.status, a.applied_on
        FROM applications a JOIN students s ON s.id = a.student_id
        JOIN opportunities o ON o.id = a.opportunity_id
        WHERE (? = '' OR a.status = ?) ORDER BY a.id DESC""", (status, status)).fetchall()
    return render_template("admin/applications.html", rows=rows, status=status, statuses=APPLICATION_STATUSES)


@app.route("/admin/applications/<int:application_id>/status", methods=["POST"])
@admin_required
def admin_application_status(application_id):
    status = request.form.get("status", "")
    if status not in APPLICATION_STATUSES:
        abort(400)
    db = get_db()
    if not db.execute("SELECT id FROM applications WHERE id = ?", (application_id,)).fetchone():
        abort(404)
    db.execute("UPDATE applications SET status = ? WHERE id = ?", (status, application_id))
    db.commit()
    flash("Application status updated. The student can see the new status.")
    return redirect(url_for("admin_applications"))


@app.route("/admin/reports")
@admin_required
def admin_reports():
    rows = get_db().execute("""SELECT c.name AS company, COUNT(DISTINCT o.id) AS opportunities,
        COUNT(a.id) AS applications,
        SUM(CASE WHEN a.status = 'Pending' THEN 1 ELSE 0 END) AS pending,
        SUM(CASE WHEN a.status = 'Accepted' THEN 1 ELSE 0 END) AS accepted,
        SUM(CASE WHEN a.status = 'Rejected' THEN 1 ELSE 0 END) AS rejected
        FROM companies c LEFT JOIN opportunities o ON o.company = c.name
        LEFT JOIN applications a ON a.opportunity_id = o.id
        GROUP BY c.id ORDER BY c.name""").fetchall()
    if request.args.get("format") == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(("Company", "Opportunities", "Applications", "Pending", "Accepted", "Rejected"))
        for row in rows:
            writer.writerow([("'" + value if value.startswith(("=", "+", "-", "@")) else value) if isinstance(value, str) else value for value in row])
        return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=internship-report.csv"})
    return render_template("admin/reports.html", rows=rows)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
