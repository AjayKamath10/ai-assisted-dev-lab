# Student Management System (SMS)

A full-stack web application for managing college students, courses, enrollments, daily attendance, and exam marks/grades. Built with a layered Python Flask REST API (SQLite + SQLAlchemy) and a responsive React (Vite, JavaScript) frontend styled with plain CSS.

---

## Features

### Authentication & Authorization
- Email + password login with JWT Bearer tokens (60-minute expiry) and session persistence on reload.
- Role-based access control enforced on both backend APIs (`401`/`403`) and frontend routes (`admin` vs `student`).
- Deactivated accounts are blocked from logging in while preserving historical records.
- Self-service password change (`POST /api/v1/auth/change-password`).

### Admin Portal
- **Dashboard**: Stat cards (active students, courses, enrollments, departments), plain-CSS students-per-department bar breakdown, and latest 5 recently added students.
- **Student Management**: Paginated list (10/page), debounced case-insensitive search (name, roll number, email), filters (department, semester, status), sorting, create student (auto-creates login account and displays one-time `temp_password` once), edit student (immutable roll number, synced login email), detail view (profile, courses, attendance, marks), and soft deactivate/reactivate with confirmation dialogs.
- **Course Management**: List, search (code/title), filter (department, semester), create, edit (immutable code), detail view with enrolled student roster, and safe delete (blocked with `409` if students are enrolled).
- **Enrollment Management**: Enroll active students into courses (blocks duplicates and inactive students) and unenroll with confirmation (removes associated course attendance and marks).
- **Attendance**: Course + date roster (max date = today), defaults to Present, Mark All Present/Absent shortcuts, idempotent upsert save, and per-course attendance summaries flagging `<75%` as **Low**.
- **Marks & Grades**: Course + assessment type (`internal_1`, `internal_2`, `assignment`, `final`) bulk entry with `0..max_marks` validation, automatic percentage calculation, and letter grade assignment (`O`, `A+`, `A`, `B+`, `B`, `C`, `F`).

### Student Portal (`/me`)
- Read-only personal profile, enrolled courses, per-course attendance summary (with **Low** `<75%` badge and `"No classes yet"` handling), marks & grades table (`"-"` when ungraded), and Change Password.
- Strict data isolation: all student endpoints use `/api/v1/me/*` derived from the JWT; accessing admin or other students' endpoints returns `403`.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.11+, Flask 3, Flask-SQLAlchemy, SQLite, Flask-JWT-Extended, Flask-CORS, Marshmallow, `python-dotenv`, `pytest` |
| **Frontend** | React 18, Vite (JavaScript), `react-router-dom` v6, `axios`, Plain CSS (CSS variables, no UI library) |
| **API Testing** | Postman CLI (`sms_api.postman_collection.json` + `sms_local.postman_environment.json`) |

---

## Setup & Run

### Prerequisites
- Python 3.11+
- Node.js 20+ (includes `npm`)
- Git
- Postman CLI (optional, for running the automated API collection)

### 1. Backend Setup & Run

```powershell
cd "Student management system/backend"

# Create and activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment variables (copy example and set secrets)
Copy-Item .env.example .env

# Seed the SQLite database (drops & recreates tables with demo data)
python seed.py

# Start the Flask API server (http://localhost:5000)
python run.py
```

> **macOS / Linux venv activation:** `source .venv/bin/activate`

Default `backend/.env.example`:
```env
FLASK_ENV=development
SECRET_KEY=change-me
JWT_SECRET_KEY=change-me-too
DATABASE_URL=sqlite:///sms.db
CORS_ORIGIN=http://localhost:5173
```

### 2. Frontend Setup & Run

Open a second terminal:

```powershell
cd "Student management system/frontend"

# Install dependencies
npm install

# Configure environment variables
Copy-Item .env.example .env

# Start the Vite dev server (http://localhost:5173)
npm run dev
```

Default `frontend/.env.example`:
```env
VITE_API_URL=http://localhost:5000/api/v1
```

Open `http://localhost:5173` in your browser.

---

## Demo Credentials

Seeded automatically by `python seed.py`:

| Role | Email | Password | Notes |
|---|---|---|---|
| **Admin** | `admin@sms.test` | `Admin@123` | Full access to dashboard, students, courses, enrollments, attendance, marks |
| **Student** | Any active seeded student email (visible in Admin -> Students list) | `Student@123` | Read-only `/me` portal (30 students seeded: 28 active, 2 inactive) |

---

## Project Structure

```text
Student management system/
├── plan.md                             # Vertical-slice implementation plan & progress log
├── README.md                           # Project overview, setup, testing & credentials
├── requirements.md                     # Functional & non-functional requirements
├── api-spec.md                         # REST API v1 contract
├── database-schema.md                  # 7-table schema, constraints & seed spec
├── backend-guidelines.md               # Flask layered architecture rules
├── frontend-guidelines.md              # React & plain CSS standards
├── setup-guide.md                      # Environment setup & troubleshooting
├── postman/
│   ├── sms_api.postman_collection.json
│   └── sms_local.postman_environment.json
├── backend/
│   ├── run.py                          # Entry point (http://localhost:5000)
│   ├── seed.py                         # Deterministic DB reset & demo data seeder
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── __init__.py                 # create_app() application factory
│   │   ├── config.py                   # Config & TestConfig
│   │   ├── extensions.py               # SQLAlchemy, JWTManager, CORS
│   │   ├── models/                     # User, Department, Student, Course, Enrollment, Attendance, Mark
│   │   ├── schemas/                    # Marshmallow validation & serialization
│   │   ├── services/                   # Business logic & DB queries
│   │   ├── routes/                     # Blueprints under /api/v1
│   │   └── utils/                      # Errors, responses, security, pagination
│   └── tests/                          # pytest suite (conftest + 7 test modules)
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api/                        # Axios client & domain API wrappers
        ├── context/                    # AuthContext, ToastContext
        ├── hooks/                      # useFetch, useDebounce
        ├── routes/                     # ProtectedRoute, RoleRedirect
        ├── components/                 # Reusable ui/ and layout/ components
        ├── pages/                      # Login, NotFound, admin/*, student/*
        ├── styles/                     # tokens.css, base.css, utilities.css
        └── utils/                      # validators.js, formatters.js, constants.js
```

---

## Running Tests & Verification

### Backend Unit & Integration Tests (`pytest`)
From `Student management system/backend/` (with `.venv` active):
```powershell
pytest -q
```

### Frontend Lint & Production Build
From `Student management system/frontend/`:
```powershell
npm run lint
npm run build
```

### End-to-End API Collection (Postman CLI)
With the Flask backend running on `http://localhost:5000` (and database seeded via `python seed.py`), run from `Student management system/`:
```powershell
postman collection run "postman/sms_api.postman_collection.json" -e "postman/sms_local.postman_environment.json"
```

---

## Screenshots

> Add 4+ screenshots of the running application here before final demo/submission (e.g., Login page, Admin Dashboard, Students List/Detail, Attendance or Marks entry, Student `/me` Portal).

---

## Known Limitations

- **Local development only**: Uses SQLite (`backend/instance/sms.db`) without schema migrations (`seed.py` resets tables on schema changes).
- **Single-institution / Admin-only entry**: No separate Teacher role yet; admins perform attendance and marks entry.
- **No email/notification delivery**: One-time temporary passwords for newly created students are displayed once in the UI rather than emailed.
- **No file uploads or CSV export**: Student photos/documents and CSV export (`FR-STU-09`) are out of MVP scope.

---

## Next Steps

1. **Teacher role**: Add `teacher_id` to `courses` so faculty can log in and manage attendance/marks for their assigned courses only.
2. **CSV & Printable Reports**: Implement filtered student CSV export (`FR-STU-09`) and printable student report cards (`@media print`).
3. **Database Migrations**: Add Flask-Migrate / Alembic for safe production schema evolution.
4. **URL-Synced Filters & Dark Mode**: Persist list search/filter/page state in URL query strings and add a CSS-variable dark theme toggle.
5. **Deployment**: Host the Flask API (e.g., Render/PythonAnywhere with Postgres) and React build (e.g., Netlify/Vercel).
