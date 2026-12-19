# Implementation Plan: Student Management System (SMS)

## 1. Overview

The Student Management System (SMS) is a local full-stack web application that replaces manual college spreadsheets with a structured, role-based system. Admin staff can manage students, courses, enrollments, daily attendance, marks/grades, and view an overview dashboard. Students can log in to a read-only self-service portal (`/me`) to view their own profile, enrolled courses, attendance summaries, and grades, as well as change their password. All authorization and validation rules are enforced on the Flask REST API backend and mirrored in the React frontend.

---

## 2. Scope (MoSCoW)

Copied from [requirements.md](requirements.md). Items marked **[Drop if time runs out]** are optional Could/stretch items.

### Must Have (Core MVP)
- **FR-AUTH-01**: User logs in with email + password
- **FR-AUTH-02**: Session persists across page reload until the token expires (60 min)
- **FR-AUTH-03**: User can log out; session data is cleared
- **FR-AUTH-04**: Role-based access on both API and UI routes
- **FR-AUTH-05**: Deactivated users cannot log in
- **FR-STU-01**: Create a student record (also creates their login account with one-time `temp_password`)
- **FR-STU-02**: List students with pagination (10 per page)
- **FR-STU-03**: Search by name, roll number or email (case-insensitive)
- **FR-STU-06**: View a student detail page (profile, courses, attendance, marks)
- **FR-STU-07**: Edit a student (roll number cannot change)
- **FR-STU-08**: Deactivate / reactivate a student (no hard delete)
- **FR-CRS-01**: Create a course (code, title, credits, department, semester, description)
- **FR-CRS-02**: List, search (code/title) and filter (department, semester) courses
- **FR-CRS-03**: Course detail page with the list of enrolled students
- **FR-CRS-04**: Edit a course (code cannot change)
- **FR-ENR-01**: Enroll a student in a course (from the course page)
- **FR-ENR-02**: Prevent duplicate enrollment
- **FR-ENR-03**: Only active students can be enrolled
- **FR-PRT-01**: Student sees own profile (read-only)
- **FR-PRT-02**: Student sees own enrolled courses
- **FR-PRT-05**: A student can never read another student's data
- **FR-DSH-01**: Stat cards: active students, courses, enrollments, departments

### Should Have (Expected Submission)
- **FR-AUTH-06**: User can change own password
- **FR-STU-04**: Filter students by department, semester and status
- **FR-CRS-05**: Delete a course only if it has no enrollments
- **FR-ENR-04**: Unenroll a student (also removes their attendance and marks for that course)
- **FR-ATT-01**: Admin picks a course and a date and marks each enrolled active student Present or Absent, then saves in one action
- **FR-ATT-02**: Future dates are rejected
- **FR-ATT-03**: Saving again for the same course and date updates the existing records (no duplicates)
- **FR-ATT-04**: Attendance summary per student per course: classes held, present, percentage, flag if below 75%
- **FR-MRK-01**: Admin picks a course and enters marks per student per assessment type (`internal_1`, `internal_2`, `assignment`, `final`)
- **FR-MRK-02**: Obtained marks must be between 0 and max marks
- **FR-MRK-03**: System computes course percentage and letter grade
- **FR-MRK-04**: Student sees their own marks and grades
- **FR-PRT-03**: Student sees own attendance summary
- **FR-PRT-04**: Student sees own marks and grades
- **FR-DSH-03**: "Recently added students" (latest 5)

### Could Have (Bonus)
- **FR-STU-05**: Sort students by name, roll number or semester *(included in backend & UI)*
- **FR-DSH-02**: Students-per-department bars (plain CSS, no chart library) *(included in dashboard)*
- **FR-STU-09**: Export the current filtered list as CSV **[Drop if time runs out]**

---

## 3. Tech Decisions

| Layer | Decision | Rationale |
|---|---|---|
| **Backend** | Python 3.11+, Flask 3 (application factory + blueprints) | Lightweight, clean separation of routes, services, schemas, and models |
| **Database / ORM** | SQLite (`backend/instance/sms.db`) via Flask-SQLAlchemy | Zero-config local DB; SQLite foreign keys enabled via `PRAGMA foreign_keys=ON` |
| **Auth** | Flask-JWT-Extended (Bearer access token, 60-min expiry) + Werkzeug password hashing | Stateless API auth; role and student ownership derived strictly from JWT claims |
| **Validation** | Marshmallow schemas on backend + hand-written `validators.js` on frontend | Backend is the source of truth; frontend mirrors rules for instant UX |
| **Frontend** | React 18 + Vite (JavaScript), `react-router-dom` v6, `axios` | Fast dev server, standard SPA routing, centralized HTTP interceptors |
| **Styling** | Plain CSS with CSS variables (`tokens.css`, `base.css`, `utilities.css` + per-component `.css`) | No external UI library (Bootstrap/MUI/Tailwind forbidden by spec) |
| **API Contract** | REST JSON under `/api/v1`, `snake_case` keys, `{ data }` / `{ data, meta }` / `{ error }` envelopes | Matches `api-spec.md` and Postman CLI collection |
| **Testing** | `pytest` (15+ independent backend tests with in-memory SQLite `TestConfig`), Postman CLI (42 requests), ESLint + Vite build | End-to-end verification of API contract, auth rules, and frontend quality |

### Folder Layout

```text
Student management system/
├── plan.md
├── README.md
├── postman/
│   ├── sms_api.postman_collection.json
│   └── sms_local.postman_environment.json
├── backend/
│   ├── run.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── __init__.py          # create_app() factory
│   │   ├── config.py            # Config, TestConfig
│   │   ├── extensions.py        # db, jwt, cors
│   │   ├── models/              # user, department, student, course, enrollment, attendance, mark
│   │   ├── schemas/             # auth, student, course, attendance, mark
│   │   ├── services/            # auth, student, course, enrollment, attendance, mark, dashboard
│   │   ├── routes/              # blueprints + /health + /departments
│   │   └── utils/               # errors, responses, security, pagination
│   └── tests/                   # conftest.py + 7 test modules
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api/                 # client.js + domain modules
        ├── context/             # AuthContext, ToastContext
        ├── hooks/               # useFetch, useDebounce
        ├── routes/              # ProtectedRoute, RoleRedirect
        ├── components/          # ui/ and layout/
        ├── pages/               # LoginPage, NotFoundPage, admin/*, student/*
        ├── styles/              # tokens.css, base.css, utilities.css
        └── utils/               # validators.js, formatters.js, constants.js
```

---

## 4. Milestones (Vertical Slices)

### M0: Setup & Walking Skeleton (45 min)
- **Goal**: Verify Flask, CORS, and React/Vite communicate end-to-end via `/api/v1/health`.
- **Tasks**:
  - [ ] Create `backend/.venv`, install dependencies from `requirements.txt`, configure `.env` and `.env.example`.
  - [ ] Implement `create_app()` in `backend/app/__init__.py` with CORS and `GET /api/v1/health`.
  - [ ] Scaffold Vite React JS app in `frontend/` with `react-router-dom`, `axios`, `.env`, and `.env.example`.
  - [ ] Build `src/api/client.js` and verify the frontend reaches `/api/v1/health` with no CORS errors.
- **Files**: `backend/run.py`, `backend/app/__init__.py`, `backend/app/config.py`, `backend/app/extensions.py`, `frontend/package.json`, `frontend/src/api/client.js`, `frontend/src/App.jsx`.
- **Acceptance check**: `GET http://localhost:5000/api/v1/health` returns `{"data":{"status":"ok"}}`; React app loads cleanly at `http://localhost:5173` with zero CORS errors.

### M1: Database Models, Seed Script & Departments Endpoint (45 min)
- **Goal**: Define all 7 relational tables with SQLite FK enforcement, deterministic demo seed data, and `GET /api/v1/departments`.
- **Tasks**:
  - [ ] Create SQLAlchemy models: `User`, `Department`, `Student`, `Course`, `Enrollment`, `Attendance`, `Mark`.
  - [ ] Enable `PRAGMA foreign_keys=ON` on SQLite connections and call `db.create_all()` in `create_app()`.
  - [ ] Implement `backend/seed.py` (5 departments, 1 admin, 30 students incl. 2 inactive, 10 courses, enrollments, 4 weeks of attendance, sample marks using `random.seed(42)`).
  - [ ] Implement `GET /api/v1/departments` (authenticated) and verify seeded DB.
- **Files**: `backend/app/models/*.py`, `backend/seed.py`, `backend/app/routes/dashboard_routes.py` (or `department_routes.py`).
- **Acceptance check**: Running `python seed.py` resets and populates `backend/instance/sms.db` deterministically; `GET /api/v1/departments` returns all 5 departments.

### M2: Authentication, RBAC & App Shell (90 min)
- **Goal**: Implement JWT login, session restoration, logout, password change, role-based guards, and the responsive app layout.
- **Tasks**:
  - [ ] Implement `utils/errors.py`, `utils/responses.py`, `utils/security.py` (`role_required`, password policy).
  - [ ] Implement `POST /auth/login`, `GET /auth/me`, and `POST /auth/change-password` with Marshmallow schemas and JWT error callbacks (401 JSON envelope).
  - [ ] Build `AuthContext`, `ToastContext`, `ProtectedRoute`, `RoleRedirect`, `AppLayout`, `Sidebar`, `Topbar`, and `LoginPage`.
  - [ ] Wire Axios request/response interceptors (attach Bearer token; redirect to `/login` with session-expired message on 401).
- **Files**: `backend/app/utils/*`, `backend/app/schemas/auth_schema.py`, `backend/app/services/auth_service.py`, `backend/app/routes/auth_routes.py`, `frontend/src/context/*`, `frontend/src/routes/*`, `frontend/src/components/layout/*`, `frontend/src/pages/LoginPage.jsx`.
- **Acceptance check** (`FR-AUTH-01`..`06`): Valid login lands on `/dashboard` (admin) or `/me` (student); wrong email/password or inactive account returns 401 `"Invalid email or password"`; reload preserves session; student hitting admin route gets redirected on UI and `403` on API; password change works and rejects wrong current password.

### M3: Students List, Search, Filters & Pagination (75 min)
- **Goal**: Allow admins to browse, search, filter, sort, and paginate students cleanly.
- **Tasks**:
  - [ ] Implement `utils/pagination.py` and `GET /api/v1/students` with `q`, `department_id`, `semester`, `status`, `sort`, `page`, `per_page`.
  - [ ] Build reusable UI components (`Table`, `Pagination`, `Badge`, `Spinner`, `EmptyState`, `ErrorMessage`, `Input`, `Select`, `Button`).
  - [ ] Build `StudentsListPage.jsx` with 300 ms debounced search, department/semester/status filters, Clear Filters button, and pagination controls.
- **Files**: `backend/app/utils/pagination.py`, `backend/app/services/student_service.py`, `backend/app/routes/student_routes.py`, `frontend/src/api/students.js`, `frontend/src/hooks/useDebounce.js`, `frontend/src/components/ui/*`, `frontend/src/pages/admin/StudentsListPage.jsx`.
- **Acceptance check** (`FR-STU-02`, `03`, `04`, `05`): 25+ students show 10 per page with `"Page 1 of N"` and total count; searching `"ana"` filters case-insensitively across name/roll/email and resets to page 1; filters combine with AND; empty search shows `"No students match your search"`.

### M4: Students Create, Detail, Edit & Deactivate/Reactivate (90 min)
- **Goal**: Complete full student lifecycle management with server + client validation and soft delete.
- **Tasks**:
  - [ ] Implement `POST /students` (creates `User` + `Student`, returns one-time `temp_password`), `GET /students/<id>`, `PUT /students/<id>` (roll number immutable, email syncs to user), `DELETE /students/<id>` (deactivate), `POST /students/<id>/reactivate`.
  - [ ] Implement `GET /students/<id>/courses`, `/attendance-summary`, and `/marks`.
  - [ ] Build `StudentFormPage.jsx` (create + edit, read-only roll number on edit, copyable one-time `temp_password` modal/banner) and `StudentDetailPage.jsx` with `ConfirmDialog` for deactivate/reactivate.
- **Files**: `backend/app/schemas/student_schema.py`, `backend/app/services/student_service.py`, `backend/app/routes/student_routes.py`, `frontend/src/utils/validators.js`, `frontend/src/pages/admin/StudentFormPage.jsx`, `frontend/src/pages/admin/StudentDetailPage.jsx`.
- **Acceptance check** (`FR-STU-01`, `06`, `07`, `08`): Creating a student shows one-time `temp_password` with `"Shown only once"`; duplicate roll/email returns `409` with field details; edit keeps roll number read-only and updates login email; deactivate blocks login while preserving data; reactivate restores login.

### M5: Courses CRUD & Enrollments (90 min)
- **Goal**: Manage courses and student enrollments with business-rule safeguards.
- **Tasks**:
  - [ ] Implement `GET/POST /courses`, `GET/PUT/DELETE /courses/<id>`, `GET /courses/<id>/students` (delete returns `409` if enrolled students exist).
  - [ ] Implement `POST /enrollments` (409 on duplicate, 422 on inactive student) and `DELETE /enrollments/<id>` (cascades/removes student's attendance & marks for that course).
  - [ ] Build `CoursesListPage.jsx`, `CourseFormPage.jsx`, and `CourseDetailPage.jsx` (enroll active-student picker, unenroll confirmation dialog).
- **Files**: `backend/app/schemas/course_schema.py`, `backend/app/services/course_service.py`, `backend/app/services/enrollment_service.py`, `backend/app/routes/course_routes.py`, `backend/app/routes/enrollment_routes.py`, `frontend/src/api/courses.js`, `frontend/src/api/enrollments.js`, `frontend/src/pages/admin/CoursesListPage.jsx`, `frontend/src/pages/admin/CourseFormPage.jsx`, `frontend/src/pages/admin/CourseDetailPage.jsx`.
- **Acceptance check** (`FR-CRS-01`..`05`, `FR-ENR-01`..`04`): Duplicate course code returns `409`; enrolling twice returns `409`; enrolling inactive student returns `422`; deleting a course with enrollments returns `409`; unenrolling confirms deletion of course attendance and marks.

### M6: Student Portal (`/me/*`) & Admin Dashboard (60 min)
- **Goal**: Deliver the student self-service portal and admin overview dashboard.
- **Tasks**:
  - [ ] Implement `GET /me/profile`, `/me/courses`, `/me/attendance`, `/me/marks` (student-only, identity derived solely from JWT) and `GET /dashboard/stats` (admin-only).
  - [ ] Build `DashboardPage.jsx` (4 stat cards, plain-CSS students-per-department bars, latest 5 recent students).
  - [ ] Build `MyProfilePage.jsx`, `MyCoursesPage.jsx`, `MyAttendancePage.jsx`, and `MyMarksPage.jsx` plus Change Password flow.
- **Files**: `backend/app/services/dashboard_service.py`, `backend/app/routes/dashboard_routes.py`, `backend/app/routes/me_routes.py`, `frontend/src/api/dashboard.js`, `frontend/src/pages/admin/DashboardPage.jsx`, `frontend/src/pages/student/*.jsx`.
- **Acceptance check** (`FR-PRT-01`..`05`, `FR-DSH-01`..`03`): Student calling `/api/v1/students/<id>` gets `403`; admin calling `/api/v1/me/profile` gets `403`; dashboard shows active student count, courses, enrollments, departments, CSS bar breakdown, and latest 5 students.

### M7: Attendance Management (60 min)
- **Goal**: Enable admins to record/update daily course attendance and compute <75% flags.
- **Tasks**:
  - [ ] Implement `GET /attendance?course_id=&date=` and atomic `PUT /attendance` (upsert, reject future dates and non-enrolled/inactive students with `422`).
  - [ ] Build `AttendancePage.jsx` (course + date picker with `max=today`, default Present, Mark All Present/Absent shortcuts, save toast).
- **Files**: `backend/app/schemas/attendance_schema.py`, `backend/app/services/attendance_service.py`, `backend/app/routes/attendance_routes.py`, `frontend/src/api/attendance.js`, `frontend/src/pages/admin/AttendancePage.jsx`.
- **Acceptance check** (`FR-ATT-01`..`04`): All students default to Present; reopening a saved date shows saved values; future date returns `422`; summary rounds percentage to 1 decimal, flags `<75%` with red `"Low"` badge, and shows `"No classes yet"` when 0 classes held.

### M8: Marks & Grades Management (60 min)
- **Goal**: Enable admins to enter assessment marks and automatically compute percentages and letter grades.
- **Tasks**:
  - [ ] Implement `GET /marks?course_id=` and atomic `PUT /marks` (upsert, validate `exam_type`, `max_marks` 1-100, `obtained_marks` 0..max_marks with `records.<index>.obtained_marks` error keys, compute percentage + grade scale O/A+/A/B+/B/C/F).
  - [ ] Build `MarksPage.jsx` (course + exam type + max marks + per-student inputs, live/saved percentage & grade display, `"-"` when null).
- **Files**: `backend/app/schemas/mark_schema.py`, `backend/app/services/mark_service.py`, `backend/app/routes/mark_routes.py`, `frontend/src/api/marks.js`, `frontend/src/pages/admin/MarksPage.jsx`.
- **Acceptance check** (`FR-MRK-01`..`04`): Out-of-range marks return `422` all-or-nothing; grade scale matches `requirements.md` section 5.6; courses with no marks display `"-"` instead of `NaN`.

### M9: Automated Tests, Polish & Documentation (60 min)
- **Goal**: Verify all backend tests, Postman CLI assertions, frontend lint/build, responsiveness, accessibility, and final documentation.
- **Tasks**:
  - [ ] Write 15+ independent `pytest` tests (`conftest.py` + `test_auth`, `test_students`, `test_courses`, `test_enrollments`, `test_attendance`, `test_marks`, `test_authorization`).
  - [ ] Run `pytest -q`, full Postman CLI collection (42 requests / 73 assertions), `npm run lint`, and `npm run build`.
  - [ ] Verify responsive layout (360px–1440px, no horizontal page scroll), visible `<label>` elements, and keyboard focus outlines.
  - [ ] Finalize `README.md` and update progress log in `plan.md`.
- **Files**: `backend/tests/*.py`, `postman/sms_api.postman_collection.json`, `README.md`, `plan.md`.
- **Acceptance check**: `pytest -q` passes 100%, Postman CLI passes 42/42 requests (73/73 assertions), `npm run lint` and `npm run build` succeed with 0 errors.

---

## 5. Risks and Unknowns

| Risk / Unknown | Impact | Mitigation |
|---|---|---|
| **JWT expiry & 401 handling in React** | Users get stuck on broken pages when a 60-min token expires | Centralize 401 interception in `src/api/client.js` to clear token and redirect to `/login` with `"Session expired, please log in again"`. |
| **SQLite foreign key enforcement off by default** | Cascading deletes or FK constraints silently skipped in SQLite | Attach a SQLAlchemy `connect` event listener executing `PRAGMA foreign_keys=ON` on every SQLite connection. |
| **All-or-nothing bulk validation (`PUT /attendance`, `PUT /marks`)** | Partial writes leave inconsistent roster data on invalid input | Validate every record in the service before writing any row; wrap upserts in a single DB transaction and rollback on error. |
| **Course code regex vs. Postman test script** | Spec requires `2-4 letters + 3 digits` (`CS301`), while a 4-digit suffix fails validation | Update Postman pre-request script to `String(Date.now()).slice(-3)` and validate against `^[A-Z]{2,4}[0-9]{3}$`. |
| **Validation drift between frontend and backend** | Frontend accepts inputs that backend rejects (or vice versa) | Treat `requirements.md` section 7 as the single source of truth; mirror exact rules in Marshmallow schemas and `frontend/src/utils/validators.js`, and display backend `error.details` inline. |
| **Division by zero / null grades** | `NaN%` displayed when no classes held or no marks entered | Return `null` from API when denominator is 0; render `"No classes yet"` for attendance and `"-"` for marks/grades in UI. |

---

## 6. Progress Log

- **Session 1 (Planning & Docs)**: Created `plan.md` with full MoSCoW scope, tech decisions, vertical-slice milestones (M0–M9), and risk mitigations; fixed course code generation in `postman/sms_api.postman_collection.json` to 3 digits; created root `README.md`. Next: verify backend pytest suite, Postman CLI collection run, and frontend lint/build.
