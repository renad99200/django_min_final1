# CourseHub — Django Course Management System

CourseHub is a small but complete educational platform built with Django. Students can browse, search, and enroll in courses; instructors can manage their own courses from a dedicated dashboard; and everything is backed by Django's built-in authentication, admin, and ORM.

This is a self-contained final project — no React, no REST API, no Docker. Just Django, templates, and a custom orange-branded UI.

---

## Features

- **Course browsing, search & filtering** — search by title, filter by category and/or instructor, all combinable via query string.
- **Course details** — instructor bio, category, level, duration, enrolled student list.
- **Categories** — browsable subject areas with course counts.
- **Instructor profiles** — public pages listing everything an instructor teaches.
- **Student registration & login** — registering automatically creates a linked `Student` profile using Django's secure password hashing.
- **Student profile** — editable bio/avatar, list of enrollments with status.
- **Enrollment workflow** — enroll, edit status, cancel — all protected against duplicate enrollment (both in the form/view and with a database `UniqueConstraint`) and restricted to the owning student.
- **Instructor authentication (Advanced Bonus)** — instructors are real Django `User` accounts linked via `Instructor.user` (OneToOne). They log in through the same login page and are routed to their own dashboard.
- **Instructor dashboard** — course count, student count, and full CRUD on the instructor's own courses only (enforced server-side, not just hidden buttons).
- **Django Admin** — every model registered with useful `list_display`, `search_fields`, and `list_filter`.
- **Responsive, custom UI** — orange-accented design system, Playwrite display font for headings, mobile-friendly navbar, empty states, flash messages, accessible forms.
- **Seed command** — populate demo categories, instructors, students, and enrollments with one command.
- **34 automated tests** covering registration, login, course browsing, enrollment, duplicate-enrollment prevention, enrollment ownership, and instructor authorization.

---

## Technologies

- Python 3 / Django (5.x/6.x)
- SQLite (default development database)
- Django Templates, Django Forms / ModelForms
- HTML5, custom CSS3 (no Bootstrap), vanilla JavaScript
- Google Fonts (Playwrite DE Grund, Poppins, Inter)
- Pillow (for image uploads)

---

## Project Structure

```text
course_management/
│
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
├── config/                  # Django project settings & root URLs
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── courses/                 # Courses, categories, instructors, enrollments
│   ├── migrations/
│   ├── templates/courses/
│   ├── tests/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py               # /courses/...
│   ├── instructor_urls.py    # /instructor/dashboard/
│   ├── instructor_public_urls.py  # /instructors/<id>/
│   ├── enrollment_urls.py    # /enrollments/<id>/edit|delete/
│   └── context_processors.py
│
├── accounts/                 # Student profiles + authentication
│   ├── migrations/
│   ├── templates/accounts/
│   ├── tests/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── management/commands/seed_data.py
│
├── templates/                 # base.html, 404.html, 403.html
├── static/
│   ├── css/style.css
│   └── js/main.js
└── media/                      # uploaded avatars / thumbnails (created at runtime)
```

---

## Models & Relationships

```text
User (Django built-in)
  │
  ├── OneToOne ──► Student   (accounts.Student)
  └── OneToOne ──► Instructor (courses.Instructor, nullable — only set for instructor accounts)

Instructor 1 ──── * Course
Category   1 ──── * Course   (nullable — a course can be uncategorized)

Student  * ──── * Course      (through Enrollment)
Enrollment: student (FK), course (FK), status, enrolled_at, updated_at
  UniqueConstraint(student, course) — a student cannot enroll in the same course twice
```

- **Student** — created automatically when someone registers through the public registration form. Do not create students through a separate custom auth system; it's just a profile on top of Django's `User`.
- **Instructor** — has an optional `user` OneToOne field. Instructors are created either via Django Admin or the `seed_data` command, then can log in with that user's credentials.
- **Course** — belongs to exactly one Instructor, optionally to one Category.
- **Enrollment** — the through-model connecting Student and Course; duplicate enrollment is blocked at both the view level (friendly message) and the database level (`UniqueConstraint`, so it's safe even under concurrent requests).

---

## Installation

### 1. Extract the project and open a terminal in the project folder

```bash
cd course_management
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. (Optional) configure environment variables

```bash
cp .env.example .env
```
The project works fine with no `.env` file — sensible development defaults are built in.

### 6. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create an admin (superuser) account

```bash
python manage.py createsuperuser
```

### 8. Seed demo data (optional but recommended)

```bash
python manage.py seed_data
```

This creates demo categories, instructors, students, courses, and enrollments — see **Demo Accounts** below for login credentials.

### 9. Start the development server

```bash
python manage.py runserver
```

### 10. Open it in your browser

See the **URLs** section below.

---

## URLs

```text
Homepage:               http://127.0.0.1:8000/
Courses:                http://127.0.0.1:8000/courses/
Course detail:          http://127.0.0.1:8000/courses/<id>/
Instructor profile:     http://127.0.0.1:8000/instructors/<id>/
Register:               http://127.0.0.1:8000/accounts/register/
Login:                  http://127.0.0.1:8000/accounts/login/
Logout:                 http://127.0.0.1:8000/accounts/logout/
Profile:                http://127.0.0.1:8000/accounts/profile/
Instructor Dashboard:   http://127.0.0.1:8000/instructor/dashboard/
Create course:          http://127.0.0.1:8000/courses/create/
Edit course:            http://127.0.0.1:8000/courses/<id>/edit/
Delete course:          http://127.0.0.1:8000/courses/<id>/delete/
Edit enrollment:        http://127.0.0.1:8000/enrollments/<id>/edit/
Cancel enrollment:      http://127.0.0.1:8000/enrollments/<id>/delete/
Admin:                  http://127.0.0.1:8000/admin/
```

---

## Demo Accounts

These are created by `python manage.py seed_data` and are for local demonstration only — **do not reuse these credentials anywhere real.**

**Instructors** (password: `Instructor123!`)
- `instructor_amina`
- `instructor_omar`
- `instructor_sara`

**Students** (password: `Student123!`)
- `student_karim`
- `student_lina`
- `student_yusuf`

**Admin** — created manually via `createsuperuser` in step 7 above (not seeded, so you choose the credentials).

---

## Running Tests

```bash
python manage.py check
python manage.py test
```

The test suite (34 tests) covers registration, login/logout, course browsing/search/filtering, enrollment, duplicate-enrollment prevention (both view- and database-level), enrollment ownership checks, and instructor authorization (create/edit/delete own courses only, dashboard access control).

All 34 tests pass as of this build.

---

## Pushing to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

**Do not commit:**
```text
.env
venv/
__pycache__/
*.pyc
db.sqlite3
media/
staticfiles/
```

These are already covered by the included `.gitignore`. The repository ships without `db.sqlite3` — running migrations (and optionally `seed_data`) will create a fresh database for you.

---

## Authorization Rules (Summary)

| Role       | Can                                                                 | Cannot                                                          |
|------------|----------------------------------------------------------------------|-------------------------------------------------------------------|
| Visitor    | Browse, search, filter, view course/instructor details               | Enroll, edit/cancel enrollment, view profile, access dashboard   |
| Student    | Everything a visitor can, plus enroll, view own profile, edit/cancel **own** enrollment | Touch another student's enrollment, manage courses, access instructor dashboard |
| Instructor | Everything a visitor can, plus access dashboard, create/edit/delete **own** courses, view students in own courses | Edit/delete another instructor's courses |

Authorization is enforced server-side in the views (ownership checks against `request.user`), not just by hiding buttons in templates.

---

## Configuration Notes

- **Static files** are served from `static/` in development (`STATICFILES_DIRS`) and collected to `staticfiles/` via `collectstatic` for production.
- **Media files** (avatars, thumbnails) are stored under `media/` and served automatically in development (`DEBUG=True`); configure a real file host (S3, etc.) for production.
- **Secrets**: `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` are read from environment variables (see `.env.example`) with safe development defaults, so nothing sensitive is hardcoded.

---

## Known Limitations

- This is an educational project: no payment processing, no video hosting, no email verification on registration.
- Course thumbnails and avatars are optional uploads — there's no server-side image cropping/resizing.
- The seed command is idempotent (`get_or_create`) so it's safe to run multiple times, but it does not remove previously seeded data if you edit the seed script.
- Password reset via email is not implemented (Django's `PasswordResetView` could be wired up later using an SMTP backend).

---

Built as a complete, runnable Django final project — browse, enroll, teach, and manage courses out of the box.
