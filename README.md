# Student Management System (StudentMS)

A web application to manage students, their attendance, marks, and reports. Built with Flask (Python) and works with SQLite by default—no MySQL required to run.

---

## Table of Contents

1. [What This Project Does (Overview)](#what-this-project-does-overview)
2. [Complete Project Explanation (Very Detailed)](#complete-project-explanation-very-detailed)
3. [Explain Like I'm 5 (ELI5)](#explain-like-im-5-eli5)
4. [Technical Summary (For Viva)](#technical-summary-for-viva)
5. [How to Run](#how-to-run)
6. [Project Structure](#project-structure)

---

## What This Project Does (Overview)

- **Add, edit, and delete students** (name, email, course).
- **Mark attendance** per subject (Present/Absent) for each student.
- **Enter marks** per subject; grades are calculated automatically (Distinction, First Class, etc.).
- **View a final report** for any student: all subjects, marks, grades, attendance %, total marks, and overall grade.
- **Business rule:** Marks can be updated only if the student is **Present** for that subject; if Absent, the system shows an alert and does not allow updating marks.

The app has three subjects: **DevOps**, **Full Stack**, and **Deep Learning**. Every student gets a row for each subject in both attendance and marks when you open their Attendance or Marks page.

---

## Complete Project Explanation (Very Detailed)

### 1. Purpose of the System

This is a **Student Management System**. Imagine a school or college where teachers need to:

- Keep a list of all students (name, email, course).
- Record who was present or absent in each subject on each day (here we store the *current* status per subject: Present or Absent).
- Enter marks for each subject and get a grade (Distinction, First Class, Second Class, Pass, Fail).
- See one combined report per student: all subjects, marks, grades, attendance percentage, total marks, and overall grade.

This project does all of that in one web application. A teacher or admin opens the website, selects a student from the dropdown, and can then go to **Attendance**, **Marks**, or **Report** for that student.

---

### 2. How the Application Works (User Flow)

1. **Home / Students page (`/` or `/students`)**  
   - You see a form to add a new student (name, email, course) and a table of all students.  
   - You can **edit** or **delete** any student from the table.

2. **Navigation bar**  
   - At the top there is a **dropdown to select a student**.  
   - Buttons: **Attendance**, **Marks**, **Report**.  
   - When you click any of these, you are taken to that page *for the selected student*. If no student is selected, you get an alert.

3. **Attendance page (`/attendance/<student_id>`)**  
   - For the chosen student, you see the three subjects (DevOps, Full Stack, Deep Learning).  
   - Each subject has a status: **Present** or **Absent**.  
   - You can change the status and save. The system creates attendance rows for each subject if they don’t exist yet.

4. **Marks page (`/marks/<student_id>`)**  
   - For the same student, you see the three subjects with current marks and grade.  
   - You can enter or update marks per subject.  
   - **Rule:** If the student is **Absent** for that subject, the app will not update marks and shows: *"Cannot update marks. Student is ABSENT for [subject]."*  
   - Grades are calculated automatically:  
     - 90+ → Distinction  
     - 75–89 → First Class  
     - 60–74 → Second Class  
     - 40–59 → Pass  
     - Below 40 → Fail  

5. **Report page (`/report/<student_id>`)**  
   - Shows one student’s **final report**:  
     - Name (and basic info).  
     - Table: Subject, Marks, Grade, Attendance %.  
     - Total marks (sum of all subject marks).  
     - Overall grade (based on average of marks).

So in short: you **manage students**, then for each student you **set attendance**, then **enter marks** (only when present), and finally **view the report**.

---

### 3. Where the Data Is Stored (Database)

The app uses a **database** to remember everything.

- **Default (no MySQL needed):** It uses **SQLite**. A file named `student_mgmt.db` is created in the project folder. All students, attendance, and marks are stored there. You don’t need to install or run MySQL.
- **Optional (for production/MySQL):** If you set the environment variable `USE_MYSQL=1` and have MySQL running with the right database and user, the app will use **MySQL** instead of SQLite.

So the “complete project” includes:

- A **backend** (Flask in Python) that handles URLs, reads/writes the database, and sends HTML to the browser.
- A **database** (SQLite or MySQL) with three tables: **students**, **attendance**, **marks**.
- **Frontend** pages (HTML templates with Bootstrap) for Students, Attendance, Marks, and Report.

---

### 4. What Each Part of the Code Does (High Level)

- **`app.py`**  
  - Connects to the database (SQLite or MySQL).  
  - Defines routes: `/`, `/students`, add/update/delete student, `/attendance/<id>`, `/marks/<id>`, `/report/<id>`.  
  - For each request it opens a database connection, runs the right queries (e.g. INSERT, UPDATE, SELECT), and returns the correct HTML page (template) with data filled in.

- **`templates/`**  
  - **base.html**: Common layout (navbar, student dropdown, Attendance / Marks / Report buttons).  
  - **students.html**: List of students + form to add + edit/delete.  
  - **attendance.html**: Per-subject Present/Absent for one student.  
  - **marks.html**: Per-subject marks and grade for one student, plus alert when absent.  
  - **report.html**: Final report (subjects, marks, grades, attendance %, total, overall grade).

- **Database tables**  
  - **students**: `id`, `name`, `email`, `course`.  
  - **attendance**: `id`, `student_id`, `subject`, `status` (Present/Absent).  
  - **marks**: `id`, `student_id`, `subject`, `marks`, `grade`.

So the “complete project” is: **Flask backend + database (SQLite/MySQL) + HTML templates** that together implement student CRUD, attendance, marks with business rules, and a report.

---

## Explain Like I'm 5 (ELI5)

Imagine you have a **big notebook** for your class.

1. **First page – list of friends**  
   You write each friend’s name, email, and which class they are in. That’s the **Students** page. You can add new friends, change their details, or remove them from the list.

2. **Second part – who was in class today?**  
   For each friend, you write next to each subject: “Present” (they came) or “Absent” (they didn’t come). That’s the **Attendance** page.

3. **Third part – their marks**  
   For each friend and each subject, you write the marks they got. But there’s a rule: **if they were absent in that subject, you are not allowed to give marks** for that subject. So first you check attendance, then you give marks. That’s the **Marks** page.

4. **Last part – one big report**  
   For one friend, you make one page that shows: all their subjects, marks, grades (like “First Class” or “Pass”), and how often they were present. You also add up all marks and say their “overall grade.” That’s the **Report** page.

Our project is like that notebook, but on the **computer**: you open a website, choose a student (friend), and do all of this by clicking and typing. The computer remembers everything in a **database** (like a digital notebook) so you don’t lose it.

**In one sentence:**  
*We built a website where you can add students, mark who was present or absent in each subject, give them marks (only when they were present), and see one big report for each student.*

---

## Technical Summary (For Viva)

### Project Title
**Student Management System (StudentMS)** — a web-based application for managing student records, attendance, and marks with an automated grading and reporting module.

### Technology Stack
- **Backend:** Python 3, Flask (WSGI web framework).
- **Database:** SQLite (default, file-based) with optional MySQL support via PyMySQL for production or existing MySQL infrastructure.
- **Frontend:** Server-side rendered HTML with Jinja2 templating; Bootstrap 5 for layout and UI components.
- **Dependencies:** `flask`, `pymysql` (and built-in `sqlite3`); no native MySQL client libraries required for default run.

### Architecture
- **MVC-oriented:** Routes in Flask map to actions; models are represented by database tables (students, attendance, marks); views are Jinja2 templates.
- **Request-response flow:** Each HTTP request is handled by a Flask route; the route obtains a request-scoped database connection (from `g`), executes queries, and returns a rendered template or redirect.
- **Database abstraction:** A thin compatibility layer allows the same Flask code to run against either SQLite (with `%s` → `?` placeholder conversion) or MySQL (PyMySQL), selected via configuration/environment (`USE_MYSQL`).

### Core Features (Technical)
1. **Student CRUD:** Create, read, update, delete student records (name, email, course) with form validation and persistent storage.
2. **Attendance management:** Per-student, per-subject (DevOps, Full Stack, Deep Learning) status (Present/Absent); rows are created on-demand when a student’s Attendance or Marks page is first accessed.
3. **Marks and grading:** Marks stored per subject; grade derived by a deterministic function (e.g. ≥90 Distinction, ≥75 First Class, ≥60 Second Class, ≥40 Pass, else Fail). **Business rule enforced in application logic:** marks update is disallowed if attendance status for that subject is Absent; user is shown an alert.
4. **Report generation:** Aggregate view per student: subject-wise marks, grade, attendance percentage; total marks (SUM); overall grade (based on average marks); rendered in a single report template.

### Database Schema (Logical)
- **students:** `id` (PK), `name`, `email`, `course`.
- **attendance:** `id` (PK), `student_id` (FK → students), `subject`, `status`.
- **marks:** `id` (PK), `student_id` (FK → students), `subject`, `marks`, `grade`.

### Design Choices
- **SQLite by default:** Enables running the project without external database setup; suitable for development, demos, and small deployments.
- **Optional MySQL:** Supports integration with existing MySQL-based infrastructure or multi-user production by setting `USE_MYSQL=1` and configuring host, user, password, database, port.
- **Server-side rendering:** No separate frontend framework; simplicity and compatibility with typical academic/viva project requirements.

### Summary Statement for Viva
*“This project is a **Student Management System** implemented as a **Flask** web application. It provides **CRUD operations** for students and manages **attendance** and **marks** per subject (DevOps, Full Stack, Deep Learning). **Grading** is automated from marks, and a **business rule** ensures marks cannot be updated when the student is marked absent in that subject. Reports aggregate marks, grades, and attendance per student. The system uses **SQLite** by default for portability and supports **MySQL** via configuration for scalability. The frontend is built with **Jinja2** templates and **Bootstrap** for a responsive UI.”*

---

## How to Run

### Prerequisites
- Python 3.7+
- No MySQL required for default run (SQLite is used).

### Setup and run (SQLite — default)

```bash
cd student-manage
pip install -r requirements.txt
python app.py
```

Then open: **http://127.0.0.1:9000**

- The first run creates `student_mgmt.db` in the project folder and the required tables.

### Optional: Use MySQL

1. Install and start MySQL; create database and user (e.g. database: `student_mgmt_final`).
2. Set environment variable and run:

```bash
USE_MYSQL=1 python app.py
```

Configure in `app.py` if needed: `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB`, `MYSQL_PORT`.

---

## Project Structure

```
student-manage/
├── app.py              # Flask app, routes, DB logic, grading
├── requirements.txt    # flask, pymysql
├── README.md            # This file
├── student_mgmt.db      # SQLite DB (created on first run; add to .gitignore)
├── templates/
│   ├── base.html       # Layout, navbar, student dropdown
│   ├── students.html   # Student list, add/edit/delete
│   ├── attendance.html # Per-subject attendance
│   ├── marks.html      # Per-subject marks and grade
│   └── report.html     # Final report per student
└── .gitignore
```

---

*This README explains the project in detail, in simple (ELI5) terms, and provides a concise technical summary suitable for a viva presentation.*
