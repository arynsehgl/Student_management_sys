from flask import Flask, render_template, request, redirect, url_for, g
import os
import sqlite3
import pymysql

app = Flask(__name__)

# ---------------- DB CONFIG ----------------
# Use SQLite by default (no MySQL needed). Set USE_MYSQL=1 and run MySQL to use MySQL.
app.config['USE_MYSQL'] = os.environ.get('USE_MYSQL', '').strip() == '1'
app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'student_mgmt_final'
app.config['MYSQL_PORT'] = 3306
app.config['SQLITE_PATH'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'student_mgmt.db')


class _SqliteCursorWrapper:
    """Cursor that accepts %s placeholders (MySQL style) and converts to ? for SQLite."""
    def __init__(self, cursor):
        self._cursor = cursor

    def execute(self, sql, args=None):
        if args is None:
            args = ()
        sql = sql.replace('%s', '?')
        return self._cursor.execute(sql, args)

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    def close(self):
        return self._cursor.close()


class _SqliteConnectionWrapper:
    """SQLite connection that exposes MySQL-style cursor (with %s -> ?)."""
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return _SqliteCursorWrapper(self._conn.cursor())

    def commit(self):
        return self._conn.commit()

    def close(self):
        return self._conn.close()


def _init_sqlite_schema(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            marks INTEGER NOT NULL,
            grade TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    conn.commit()
    cur.close()


def get_db():
    """Get request-scoped DB connection. Uses SQLite by default; MySQL if USE_MYSQL=1 and reachable."""
    if 'db' not in g:
        if app.config['USE_MYSQL']:
            try:
                g.db = pymysql.connect(
                    host=app.config['MYSQL_HOST'],
                    user=app.config['MYSQL_USER'],
                    password=app.config['MYSQL_PASSWORD'],
                    database=app.config['MYSQL_DB'],
                    port=app.config['MYSQL_PORT'],
                )
                g.use_sqlite = False
            except pymysql.err.OperationalError:
                g.db = None
                raise
        else:
            conn = sqlite3.connect(app.config['SQLITE_PATH'])
            _init_sqlite_schema(conn)
            g.db = _SqliteConnectionWrapper(conn)
            g.use_sqlite = True
    return g.db


@app.errorhandler(pymysql.err.OperationalError)
def handle_db_error(e):
    """Show friendly message when MySQL is not running."""
    return (
        "<h1>Database unavailable</h1>"
        "<p>MySQL is not running or not reachable at {}:{}. "
        "Start MySQL and ensure database <code>{}</code> exists, "
        "or run without USE_MYSQL=1 to use SQLite instead.</p>".format(
            app.config['MYSQL_HOST'],
            app.config['MYSQL_PORT'],
            app.config['MYSQL_DB'],
        ),
        503,
        {"Content-Type": "text/html; charset=utf-8"},
    )


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


class _MySQLCompat:
    """Compatibility wrapper so existing code can use mysql.connection like Flask-MySQLdb."""
    @property
    def connection(self):
        return get_db()


mysql = _MySQLCompat()

# ---------------- SUBJECTS ----------------
SUBJECTS = ["DevOps", "Full Stack", "Deep Learning"]

# ---------------- GRADE LOGIC ----------------
def calculate_grade(marks):
    marks = int(marks)
    if marks >= 90:
        return "Distinction"
    elif marks >= 75:
        return "First Class"
    elif marks >= 60:
        return "Second Class"
    elif marks >= 40:
        return "Pass"
    else:
        return "Fail"

# ---------------- ENSURE SUBJECT ROWS ----------------
def ensure_subject_rows(student_id):
    cur = mysql.connection.cursor()

    for subject in SUBJECTS:
        cur.execute(
            "SELECT id FROM attendance WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO attendance (student_id, subject, status) VALUES (%s,%s,'Absent')",
                (student_id, subject)
            )

        cur.execute(
            "SELECT id FROM marks WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO marks (student_id, subject, marks, grade) VALUES (%s,%s,0,'Fail')",
                (student_id, subject)
            )

    mysql.connection.commit()
    cur.close()

# ---------------- NAVBAR STUDENTS ----------------
@app.context_processor
def inject_students():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name FROM students")
    students = cur.fetchall()
    cur.close()
    return dict(nav_students=students)

# ====================================================
# STUDENTS CRUD
# ====================================================
@app.route("/", methods=["GET", "POST"])
@app.route("/students", methods=["GET", "POST"])
def students():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        cur.execute(
            "INSERT INTO students (name, email, course) VALUES (%s,%s,%s)",
            (request.form["name"], request.form["email"], request.form["course"])
        )
        mysql.connection.commit()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    cur.close()

    return render_template("students.html", students=students)

@app.route("/update_student/<int:student_id>", methods=["POST"])
def update_student(student_id):
    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE students SET name=%s, email=%s, course=%s WHERE id=%s",
        (request.form["name"], request.form["email"], request.form["course"], student_id)
    )
    mysql.connection.commit()
    cur.close()
    return redirect("/students")

@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM students WHERE id=%s", (student_id,))
    mysql.connection.commit()
    cur.close()
    return redirect("/students")

# ====================================================
# ATTENDANCE
# ====================================================
@app.route("/attendance/<int:student_id>", methods=["GET", "POST"])
def attendance(student_id):
    ensure_subject_rows(student_id)
    cur = mysql.connection.cursor()

    if request.method == "POST":
        cur.execute(
            "UPDATE attendance SET status=%s WHERE student_id=%s AND subject=%s",
            (request.form["status"], student_id, request.form["subject"])
        )
        mysql.connection.commit()

    cur.execute(
        "SELECT subject, status FROM attendance WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    attendance_data = cur.fetchall()
    cur.close()

    return render_template("attendance.html", student_id=student_id, attendance=attendance_data)

# ====================================================
# MARKS
# ====================================================
@app.route("/marks/<int:student_id>", methods=["GET", "POST"])
def marks(student_id):
    ensure_subject_rows(student_id)
    cur = mysql.connection.cursor()
    alert_message = None

    if request.method == "POST":
        subject = request.form["subject"]
        marks_val = int(request.form["marks"])

        cur.execute(
            "SELECT status FROM attendance WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        status = cur.fetchone()

        if status and status[0] == "Absent":
            alert_message = f"Cannot update marks. Student is ABSENT for {subject}."
        else:
            grade = calculate_grade(marks_val)
            cur.execute(
                "UPDATE marks SET marks=%s, grade=%s WHERE student_id=%s AND subject=%s",
                (marks_val, grade, student_id, subject)
            )
            mysql.connection.commit()

    cur.execute(
        "SELECT subject, marks, grade FROM marks WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    marks_data = cur.fetchall()
    cur.close()

    return render_template("marks.html", student_id=student_id, marks=marks_data, alert_message=alert_message)

# ====================================================
# REPORT
# ====================================================
@app.route("/report/<int:student_id>")
def report(student_id):
    cur = mysql.connection.cursor()

    cur.execute("SELECT id, name, email, course FROM students WHERE id=%s", (student_id,))
    student = cur.fetchone()

    cur.execute(
        "SELECT subject, marks, grade FROM marks WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    marks_data = cur.fetchall()

    cur.execute("SELECT SUM(marks), AVG(marks) FROM marks WHERE student_id=%s", (student_id,))
    total, avg = cur.fetchone()
    total = total or 0
    overall_grade = calculate_grade(avg or 0)

    attendance_percent = {}
    for subject in SUBJECTS:
        cur.execute(
            "SELECT status FROM attendance WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        status = cur.fetchone()
        attendance_percent[subject] = 100 if status and status[0] == "Present" else 0

    cur.close()

    return render_template(
        "report.html",
        student=student,
        marks=marks_data,
        total=total,
        overall_grade=overall_grade,
        attendance_percent=attendance_percent
    )

# ====================================================
# RUN APP
# ====================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)
