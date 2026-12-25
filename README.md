# School Management System

A Django web application that runs a school's daily operations for three roles — Admin, Teacher and Student — each with their own dashboard and permissions.

This was the final project of the Python Programming course at YHA Computer Training Center (July 2026).

## Features

- **Role-based login** — Admin, Teacher and Student log in with their user ID and password and are sent to their own dashboard.
- **Student, teacher, course and subject management** — full CRUD, with auto-generated IDs (`ADM-YYYY-0001`, `TCH-YYYY-0001`, `STU-YYYY-0001`).
- **Enrolment and teacher assignment** — enrol students in courses and assign teachers to subjects.
- **Attendance tracking** — record attendance and see present / absent rates.
- **Exams** — exam timetables and results with automatic A / B / C / F grading.
- **Fees** — invoices with paid / pending status and remaining balance per student.
- **Student portal** — students can view their own attendance, results and fees.

## Tech Stack

- **Python / Django 6** (`school_app` + `school_management` project)
- **MySQL** — database `school_management`
- **SQLite** — `db.sqlite3` is included in the repo, but `settings.py` is currently configured for MySQL
- **HTML / CSS / Bootstrap** — templates in `school_app`

## Project Structure

```text
school_management/
├── manage.py
├── db.sqlite3
├── school_management/   # project settings, urls, wsgi
│   └── settings.py
├── school_app/          # the app: models, views, urls, templates
│   ├── models.py        # Admin, Teacher, Student, Subject, Course,
│   │                    # TeacherAssignment, Account, StudentEnrollment,
│   │                    # Attendance, Invoice, Exam, ExamResult, ...
│   ├── views.py
│   └── urls.py
└── media/               # uploaded profile pictures
```

## Run Locally

```bash
git clone https://github.com/aungKphyo/school_management.git
cd school_management

# 1. Create a MySQL database named school_management
# 2. Update the MySQL credentials in school_management/settings.py

pip install django
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and log in with an Admin, Teacher or Student ID.

> Note: `DEBUG` is on and the database credentials in `settings.py` are development defaults — change them before any production use.

## Author

**Aung Khant Phyo** — Computer Science applicant, Fall 2027

- Portfolio: https://aungKphyo.github.io
- GitHub: https://github.com/aungKphyo
