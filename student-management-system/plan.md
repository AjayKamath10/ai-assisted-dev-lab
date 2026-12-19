# Student Management System Plan

**Status:** In progress; M0 and M1 are complete.
**Source of truth:** `docs/requirements.md` and the supporting documents in `docs/`.
**Target:** About 10 hours across 2 days. The workflow's suggested milestones total
about 11 hours; finish all Must and Should requirements before considering Could items.

## Overview

Build a local student management web app for college staff and students.
The React frontend will use a Flask REST API and SQLite database.
Admins manage academic records; students can view only their own records.
The app will follow the supplied API, validation, security, accessibility, and testing requirements.

## Scope

### Must

- **Authentication and authorization:** FR-AUTH-01 through FR-AUTH-05.
- **Student management:** FR-STU-01, FR-STU-02, FR-STU-03, FR-STU-06, FR-STU-07,
  FR-STU-08.
- **Course management:** FR-CRS-01 through FR-CRS-04.
- **Enrollment:** FR-ENR-01 through FR-ENR-03.
- **Student portal:** FR-PRT-01, FR-PRT-02, FR-PRT-05.
- **Dashboard:** FR-DSH-01.
- Walking skeleton, seeded local data, required backend tests, setup documentation,
  and project documentation from the supplied requirements.

### Should

- **Authentication:** FR-AUTH-06 (change own password).
- **Student management:** FR-STU-04 (department, semester, and status filters).
- **Course management:** FR-CRS-05 (delete only when no enrollments exist).
- **Enrollment:** FR-ENR-04 (unenroll and remove that enrollment's attendance and marks).
- **Attendance:** FR-ATT-01 through FR-ATT-04.
- **Marks and grades:** FR-MRK-01 through FR-MRK-04.
- **Student portal:** FR-PRT-03 and FR-PRT-04.
- **Dashboard:** FR-DSH-03 (five most recently added students).

### Deferred

- Could items: FR-STU-05, FR-STU-09, and FR-DSH-02.
- Teacher role and all other stretch goals in `docs/requirements.md` section 10.
- Other non-goals in `docs/requirements.md` section 2.

If time becomes constrained, stop before Could/stretch work; do not silently drop
Must or Should requirements. Revisit scope with the project owner if the target cannot
fit the available time.

## Technical decisions

- Use the required stack only: React 18 with JavaScript and Vite, plain CSS,
  React Router v7, Axios, Python 3.11+, Flask 3, Flask-SQLAlchemy, SQLite,
  Flask-JWT-Extended, Marshmallow, Flask-CORS, python-dotenv, and pytest.
- Keep frontend and backend in `frontend/` and `backend/`; keep the provided
  reference documents in `docs/`.
- Follow route → schema → service → model layering on the backend, and the
  provided API/context/page structure on the frontend.
- Use the specified API contract, JSON envelopes, UTC timestamps, validation rules,
  backend authorization, and seeded development accounts. Never commit `.env` or
  the SQLite database.
- React Router v7 is a documented deviation from the frontend guide's v6 pin:
  the owner approved v7 after npm audit reported v6 advisories; use its
  declarative routing API.
- No UI/UX-specific route/layout document was supplied. At the user's direction,
  derive pages and presentation only from the explicit routes, behaviors, and
  accessibility requirements in the supplied documents; do not add product scope.
- No additional dependencies or stretch features are planned without approval.

## Milestones

Each milestone is a working vertical slice: backend behavior, focused tests/API
verification, and its usable frontend path. Expected file paths are indicative and
must stay within `backend/`, `frontend/`, `docs/`, or the project root.

### M0 — Setup and walking skeleton (45 min)

- [x] Add the required project `AGENTS.md`, `.gitignore` entries, and environment examples.
- [x] Create the Flask app factory, config, extensions, health endpoint, and test config.
- [x] Scaffold the Vite React app and show the health-check result on its first page.
- [x] Run both apps and verify the configured CORS origin.

**Expected files:** `AGENTS.md`, `.gitignore`, `backend/.env.example`,
`backend/requirements.txt`, `backend/run.py`, `backend/app/`, `backend/tests/`,
`frontend/.env.example`, `frontend/package.json`, `frontend/src/`.

**Acceptance check:** `GET /api/v1/health` returns `{"data":{"status":"ok"}}`;
the React page shows “API OK” from that endpoint without a CORS error.

### M1 — Data model, seed, and departments (45 min)

- [x] Add the schema's models, relationships, uniqueness/check constraints, and indexes.
- [x] Add a re-runnable seed script with the specified departments, admin, students,
  courses, enrollments, attendance, and marks.
- [x] Add the authenticated departments endpoint and a focused test.
- [x] Run the seed script twice and verify it produces the documented demo data.

**Expected files:** `backend/app/models/`, `backend/app/routes/`,
`backend/app/services/`, `backend/seed.py`, `backend/tests/`.

**Acceptance check:** the seed creates the counts and demo accounts specified in
`docs/database-schema.md`; `GET /departments` returns the documented department shape.

### M2 — Authentication and protected app shell (90 min)

- [ ] Implement login, current-user lookup, JWT expiry, password hashing, and
  role checks with consistent errors.
- [ ] Add login, logout, session restoration, protected routes, and role redirects.
- [ ] Verify admin and student destinations, invalid credentials, inactive accounts,
  and no-token/incorrect-role API responses.

**Expected files:** `backend/app/schemas/auth_schema.py`,
`backend/app/services/auth_service.py`, `backend/app/routes/auth_routes.py`,
`backend/app/utils/`, `backend/tests/test_auth.py`,
`backend/tests/test_authorization.py`, `frontend/src/api/`, `frontend/src/context/`,
`frontend/src/routes/`, `frontend/src/pages/LoginPage.jsx`, `frontend/src/App.jsx`.

**Acceptance check:** valid admin/student credentials land on `/dashboard` or `/me`;
wrong email/password use the same “Invalid email or password” message; refresh
restores a valid session; logout clears it; protected APIs return 401 without a token
and 403 for a student on an admin endpoint.

### M3 — Student list, search, filters, and details (75 min)

- [ ] Implement admin student listing, pagination, case-insensitive search, and
  Should-priority filters.
- [ ] Implement student detail with profile, courses, attendance, and marks data.
- [ ] Add loading, empty, error, and success states and test pagination/search/auth.

**Expected files:** student model/schema/service/routes and tests under `backend/`;
student API modules and admin list/detail pages under `frontend/src/`.

**Acceptance check:** with 25 records, show 10 per page with the correct page count,
disabled end buttons, and total; after 300 ms without typing, search matches names,
roll number, and email case-insensitively and resets to page 1; an empty search
result says “No students match your search”. Detail shows department, semester,
status, courses, per-course attendance, and marks, including empty states.

### M4 — Student create, edit, deactivate, and reactivate (90 min)

- [ ] Implement create with atomic student/user creation and a one-time temporary
  password response.
- [ ] Implement edit with immutable roll number and synchronized login email.
- [ ] Implement deactivate/reactivate without deleting student history.
- [ ] Add frontend field validation, confirmation, one-time password display, and
  success/error feedback; cover duplicate and invalid inputs with tests.

**Expected files:** student schemas/services/routes/tests and frontend student
form/detail components and validation utilities.

**Acceptance check:** valid creation returns a student login and a `temp_password`
shown once with “Shown only once”; duplicate roll/email returns 409 and a field error;
roll number is read-only on edit; email changes update the login email; deactivation
asks for confirmation, disables login, and retains data; reactivation restores login.

### M5 — Courses and enrollment (90 min)

- [ ] Implement course create/list/search/filter/detail/edit and guarded deletion.
- [ ] Implement enrollment and unenrollment, preventing duplicates and inactive
  student enrollment; remove attendance/marks on unenrollment.
- [ ] Add course pages, enrollment controls, confirmations, and focused tests.

**Expected files:** course/enrollment schemas, services, routes, models as needed,
backend tests, and frontend course/enrollment API modules and pages.

**Acceptance check:** duplicate course code returns 409; a course detail shows
enrollment count and linked students; enrollment updates the table without reload;
duplicate enrollment returns 409; inactive students cannot enroll; deleting an
enrolled course returns 409; unenrollment confirms that attendance and marks are removed.

### M6 — Dashboard and student self-service (60 min)

- [ ] Implement dashboard statistics and five recently added students.
- [ ] Implement token-derived `/me` profile and course endpoints; do not accept a
  client-supplied student ID.
- [ ] Build the admin dashboard and read-only student profile/course pages.
- [ ] Test ownership and role restrictions.

**Expected files:** dashboard and `/me` routes/services, tests, and frontend
dashboard and student portal pages/API modules.

**Acceptance check:** dashboard shows active students, courses, enrollments, and
departments; student pages show only the authenticated student's profile and courses;
a student requesting another student's admin record gets 403.

### M7 — Attendance (60 min)

- [ ] Implement roster retrieval and atomic upsert for a course/date.
- [ ] Reject future dates and students not actively enrolled; test no-duplicate updates.
- [ ] Add attendance entry UI, defaults/shortcuts, and student/admin summaries.

**Expected files:** attendance schema/service/routes/tests and frontend attendance
API, admin page, and portal summary.

**Acceptance check:** all roster entries default to Present in the UI; reopening a
saved course/date shows prior values; repeated saves update records without duplicates;
future dates return 422; attendance is present/classes held × 100 rounded to one
decimal; below 75% shows “Low”; zero classes shows “No classes yet”.

### M8 — Marks and grades (60 min)

- [ ] Implement validated bulk upsert by course and assessment type.
- [ ] Implement percentage/grade/grade-point calculations and test grade boundaries
  and the no-marks case.
- [ ] Add marks entry UI and read-only student marks page.

**Expected files:** marks schema/service/routes/tests and frontend marks API,
admin page, and portal page.

**Acceptance check:** obtained marks are between 0 and max marks; course percentage
uses only entered assessments and the specified grade scale; no marks yields null
percentage/grade and displays “-”, never `NaN`.

### M9 — Verification, accessibility, and documentation (60 min)

- [ ] Reach at least 15 meaningful backend tests and run `pytest -q`.
- [ ] Run frontend lint/build and verify responsive, keyboard, labels, and focus states.
- [ ] Complete the manual acceptance checklist; record any unverified items honestly.
- [ ] Finish setup instructions, demo credentials, project structure, screenshots, and
  limitations in the project README.

**Expected files:** relevant backend/frontend tests and fixes, project `README.md`,
`docs/testing-and-acceptance.md` checklist updates, and screenshots if available.

**Acceptance check:** `pytest -q`, `npm run lint`, and `npm run build` pass; manual
acceptance scenarios are exercised at 360, 768, and 1280 px; README contains the
required run steps, demo credentials, feature list, and at least four genuine screenshots.

## Risks and open questions

- **Missing `ui-ux-spec.md`:** referenced by the supplied requirements and frontend
  guidelines but not included in the repository or copied docs. Per the user's
  direction, derive route/layout details only from the other specifications.
- **Time estimate:** the target says about 10 hours, while the suggested slices total
  about 11 hours. Prioritize a verified vertical slice each milestone and do not claim
  unfinished acceptance criteria as complete.
- **Authentication and privacy:** enforce role/ownership on the API, store only hashed
  passwords, keep secrets out of source, and never expose another student's records.
- **SQLite cascades and seed reset:** verify foreign-key/cascade behavior and clearly
  document that seeding resets the local development database.
- **Screenshots/manual verification:** capture only after the app runs; do not represent
  untested flows or unavailable UI states as verified.

## Progress log

- **Session 1:** Created the project plan before implementation. M0 is complete:
  backend tests pass, frontend lint/build pass, and the browser confirms “API OK”.
- **Session 2:** M1 is complete: all seven backend tests pass; the seed resets and
  recreates five departments, 30 students, 10 courses, 112 enrollments, 1,344
  attendance rows, and sample marks. Frontend lint/build pass.
- **Decision:** Use React Router v7 as approved by the project owner; document the
  deviation from the v6 requirement and verify its declarative route behavior.
- **Next:** Implement M2 authentication and protected routes.
