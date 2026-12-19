# Student Management System Plan

## Overview

Build a local Student Management System for administrators and students using
Flask, SQLite/SQLAlchemy, React, and plain CSS. Start with the smallest working
app, then add one user-visible feature per milestone. Each feature is built,
tested, demonstrated, and reviewed before the next begins.

## Scope

The owner selected all Must, Should, and Could/stretch items. Nothing is dropped
in this plan. Because the full scope is larger than a basic two-day solo build,
the core app is sequenced first and stretch items remain later milestones; the
owner must approve any schedule or scope adjustment.

### Must

- [ ] FR-AUTH-01–05: login, session persistence, logout, role-based access, and
  blocking inactive users.
- [ ] FR-STU-01–03, FR-STU-06–08: create, paginate, search, view, edit, deactivate,
  and reactivate students.
- [ ] FR-CRS-01–04: create, list/search/filter, view, and edit courses.
- [ ] FR-ENR-01–03: enroll active students and prevent duplicate enrollments.
- [ ] FR-PRT-01–02, FR-PRT-05: student profile and courses, restricted to the
  authenticated student.
- [ ] FR-DSH-01: admin dashboard statistic cards.

### Should

- [ ] FR-AUTH-06: change password.
- [ ] FR-STU-04: student filters.
- [ ] FR-CRS-05: delete a course only when it has no enrollments.
- [ ] FR-ENR-04: unenroll and remove related attendance and marks.
- [ ] FR-ATT-01–04: attendance entry, future-date validation, upsert, and summaries.
- [ ] FR-MRK-01–04: marks entry, validation, grade calculation, and student view.
- [ ] FR-PRT-03–04: student attendance and marks views.
- [ ] FR-DSH-03: latest five students.

### Could and stretch

- [ ] FR-STU-05: student sorting.
- [ ] FR-STU-09: student CSV export.
- [ ] FR-DSH-02: CSS-only department chart.
- [ ] Teacher role for assigned courses.
- [ ] Marks report export.
- [ ] Printable report card.
- [ ] Dark mode.
- [ ] URL-synced list state.
- [ ] Flask-Migrate.
- [ ] Deployment.

## Technical decisions

- Follow the fixed stack in the supplied guides: Python 3.11+, Flask 3,
  Flask-SQLAlchemy, SQLite, JWT, Marshmallow, pytest, React 18/JavaScript, Vite,
  Axios, and plain CSS.
- Follow `backend-guidelines.md` route → service → model layering and
  `frontend-guidelines.md` component, API, accessibility, and responsive rules.
- Use `api-spec.md` as the contract for paths, data shapes, status codes, and
  authorization. Validate on the backend as well as the frontend.
- Keep secrets in local `.env` files; commit example files only.
- Keep the working project in this folder. The seed database is local demo data;
  `seed.py` resets and recreates it, so never run it on data that must be kept.
- Add `AGENTS.md` and the required project README as separate documentation tasks.
- `ui-ux-spec.md` is referenced by the supplied requirements but is not present.
  Final page layouts/routes remain subject to that document.

## Iteration rules

1. Finish only the current numbered milestone; do not start its successor early.
2. Keep every milestone small: one user-visible feature, typically 30–60 minutes.
   Split further if it grows beyond that.
3. Include the relevant database/API work, UI, and focused tests in the same
   feature slice where practical. Keep the app runnable at every checkpoint.
4. Before coding a milestone, list the files expected to change. Do not edit
   unrelated files.
5. Demonstrate the milestone's acceptance check and pause for owner review.
6. Update this plan's checkboxes and progress log only after the owner accepts
   the completed slice.
7. No implementation starts until the owner approves this plan.

## Milestones

### M0 — Basic app and API connection

- **Goal:** A minimal React page runs and visibly confirms the Flask API is up.
- **Tasks**
  - [ ] Create the backend/frontend skeleton and environment examples.
  - [ ] Add the Flask app factory, CORS configuration, and health endpoint.
  - [ ] Create one React page that calls the health endpoint and shows loading,
    success, or error.
  - [ ] Add `.gitignore` and a project `AGENTS.md`.
- **Files:** `backend/run.py`, `backend/requirements.txt`, `backend/.env.example`,
  `backend/app/`, `frontend/package.json`, `frontend/.env.example`,
  `frontend/src/main.jsx`, `frontend/src/App.jsx`, `frontend/src/api/client.js`,
  `frontend/src/pages/HealthPage.jsx`, `.gitignore`, `AGENTS.md`.
- **Acceptance:** `GET /api/v1/health` returns `{"data":{"status":"ok"}}`; the
  browser page shows “API OK”; no CORS error.
- **Estimate:** 45–60 minutes.

### M1 — Admin login

- **Goal:** An admin can submit credentials and reach a protected landing page.
- **Tasks**
  - [ ] Add SQLAlchemy/JWT extensions, the user model, and a seeded demo admin.
  - [ ] Add `POST /auth/login` with hashed-password verification and validation.
  - [ ] Add the login form and a minimal `/dashboard` placeholder.
  - [ ] Keep the token in app memory for this milestone; persistence is M3.
  - [ ] Test valid credentials, malformed input, inactive user, and uniform
    wrong-credential response.
- **Files:** backend requirements/config/extensions, user model, auth
  schema/service/routes, `seed.py`, tests, frontend `package.json`,
  `api/auth.js`, `App.jsx`, `LoginPage.jsx`, in-memory session state.
- **Acceptance:** Valid admin login lands on `/dashboard`; wrong email and wrong
  password both show “Invalid email or password”; malformed/missing fields use
  the documented validation response.
- **Estimate:** 45–75 minutes.

### M2 — Department lookup

- **Goal:** Add the authenticated department lookup that later forms can reuse.
- **Tasks**
  - [ ] Add the department model and seed the five specified departments.
  - [ ] Add JWT-protected `GET /api/v1/departments` and focused tests.
  - [ ] Display the returned departments in a small page while the in-memory
    login session is active.
- **Files:** `backend/app/models/department.py`,
  `backend/app/routes/department_routes.py`, department service/schema,
  `backend/seed.py`, department tests, `frontend/src/api/departments.js`,
  department page/component.
- **Acceptance:** Authenticated `GET /departments` returns all departments in
  the specified `{ "data": [...] }` shape; unauthenticated access returns 401.
- **Estimate:** 30–60 minutes.

### M3 — Session restore and logout

- **Goal:** Login survives refresh and logout removes the session.
- **Tasks**
  - [ ] Add `/auth/me` and client token storage under `sms_token`.
  - [ ] Restore the user on app startup and handle expired-token redirects.
  - [ ] Add logout and verify protected content is not revealed by browser Back.
- **Files:** auth service/routes/tests, API client, `AuthContext.jsx`,
  protected-route components, topbar/logout UI.
- **Acceptance:** Refresh keeps a valid session; logout clears it; an expired
  token redirects to `/login` with the session-expired message.
- **Estimate:** 30–60 minutes.

### M4 — Role protection

- **Goal:** Admin-only routes and APIs reject student access.
- **Tasks**
  - [ ] Seed one demo student account and add the backend role decorator.
  - [ ] Restrict the student URL path in the React router.
  - [ ] Test no-token `401`, student-to-admin `403`, and correct-role access.
- **Files:** security utilities, auth/authorization tests, protected routes,
  role redirects, app navigation.
- **Acceptance:** A student entering `/students` is redirected to `/me`; an
  admin API called with a student token returns `403`.
- **Estimate:** 30–60 minutes.

### M5 — Student list with pagination

- **Goal:** Admin sees a paginated list of students.
- **Tasks**
  - [ ] Add student model and initial student seed records.
  - [ ] Implement `GET /students` with 10-per-page metadata.
  - [ ] Build a table with total count, page indicator, and boundary-aware buttons.
  - [ ] Test first, middle, last, and out-of-range pages.
- **Files:** student model/schema/service/routes, pagination utility and tests,
  `frontend/src/api/students.js`, `StudentsListPage.jsx`, table/pagination UI.
- **Acceptance:** With 25 students, show 10 per page, “Page 1 of 3”, total count,
  and disabled Previous/Next at the relevant ends.
- **Estimate:** 45–75 minutes.

### M6 — Student search

- **Goal:** Search students by name, roll number, or email.
- **Tasks**
  - [ ] Add case-insensitive `q` search to the service and API test.
  - [ ] Add a 300 ms debounced search input.
  - [ ] Reset to page 1 on a new search and show the specified no-match state.
- **Files:** student service/schema/route/tests, student API module,
  `useDebounce.js`, `StudentsListPage.jsx`.
- **Acceptance:** Typing “ana” and pausing 300 ms searches first name, last name,
  roll number, and email; no matches show “No students match your search”.
- **Estimate:** 30–45 minutes.

### M7 — Student filters

- **Goal:** Combine department, semester, and status filters with search.
- **Tasks**
  - [ ] Add and validate filters in the list endpoint.
  - [ ] Add filter controls and “Clear filters”.
  - [ ] Test filters individually and combined with search (AND).
- **Files:** student schema/service/route/tests, department API module,
  `StudentsListPage.jsx`, filter components.
- **Acceptance:** Filters combine with search using AND; “Clear filters” resets
  the list controls.
- **Estimate:** 30–60 minutes.

### M8 — Create student

- **Goal:** Admin creates a student and login account in one operation.
- **Tasks**
  - [ ] Add request schema and server-side field validation.
  - [ ] Create student/user atomically and return the temporary password once.
  - [ ] Build controlled form with field errors and a one-time copyable password.
  - [ ] Test valid input, invalid fields, duplicate email, and duplicate roll.
- **Files:** student/user schemas, service/routes/tests, `StudentFormPage.jsx`,
  validators, API functions, form/error UI.
- **Acceptance:** A valid create adds a student login and shows `temp_password`
  once with “Shown only once”; duplicate fields return field-specific `409`.
- **Estimate:** 45–75 minutes.

### M9 — Student detail

- **Goal:** Admin can open a student's record and see current related-data states.
- **Tasks**
  - [ ] Add `GET /students/<id>` and serialization.
  - [ ] Add a detail page for personal info, department, semester, and status.
  - [ ] Show explicit empty states where course/attendance/marks data is not yet
    available; enrich this page in later milestones.
- **Files:** student schema/service/route/tests, student API module,
  `StudentDetailPage.jsx`, detail components/CSS.
- **Acceptance:** FR-STU-06: detail shows profile, courses, attendance, and marks,
  with empty states when related data does not exist.
- **Estimate:** 30–60 minutes.

### M10 — Edit student

- **Goal:** Admin updates allowed student fields without changing the roll number.
- **Tasks**
  - [ ] Add `PUT /students/<id>` and ensure email updates the linked user.
  - [ ] Make roll number read-only and show field errors/success toast.
  - [ ] Test valid update, duplicate email, and rejected/ignored roll number.
- **Files:** student schema/service/route/tests, student form/API modules.
- **Acceptance:** Roll number is read-only; changing email updates the login email;
  saving shows a success toast.
- **Estimate:** 30–60 minutes.

### M11 — Deactivate and reactivate student

- **Goal:** Admin can disable/re-enable a student without deleting their history.
- **Tasks**
  - [ ] Implement deactivate/reactivate service and endpoints.
  - [ ] Confirm the action in the UI and update the status badge.
  - [ ] Test that inactive students cannot log in.
- **Files:** student service/routes/tests, student detail/list UI, confirmation
  dialog and status badge.
- **Acceptance:** Confirming Deactivate changes status to inactive, blocks login,
  and preserves the student's data; Reactivate reverses it.
- **Estimate:** 30–45 minutes.

### M12 — Course list, search, and filters

- **Goal:** Admin can find courses by code/title, department, and semester.
- **Tasks**
  - [ ] Add course model and list endpoint with pagination and query validation.
  - [ ] Add search/filter controls and all four list states.
  - [ ] Test search and combined filters.
- **Files:** course model/schema/service/routes/tests, course API module,
  `CoursesListPage.jsx`, list controls.
- **Acceptance:** FR-CRS-02: list, search code/title, and filter by department
  and semester.
- **Estimate:** 45–75 minutes.

### M13 — Create course

- **Goal:** Admin creates a course with validated fields.
- **Tasks**
  - [ ] Add create schema/service/route and unique course-code handling.
  - [ ] Add controlled form, department selector, field errors, and success state.
  - [ ] Test valid course, duplicate code, and invalid fields.
- **Files:** course schema/service/route/tests, course API module,
  `CourseFormPage.jsx`, validators.
- **Acceptance:** FR-CRS-01: duplicate course code returns `409` and the form
  shows “Course code already exists”.
- **Estimate:** 30–60 minutes.

### M14 — Course detail and enrolled-student list

- **Goal:** Admin can inspect one course and its enrolled students.
- **Tasks**
  - [ ] Add course detail and enrolled-student endpoints.
  - [ ] Show course fields, enrollment count, and enrolled-student table.
  - [ ] Test empty and populated enrollment lists.
- **Files:** course/enrollment services/routes/schemas/tests,
  `CourseDetailPage.jsx`, course/enrollment API modules.
- **Acceptance:** FR-CRS-03: show course info, enrollment count, and enrolled
  students with roll number, name, and student link.
- **Estimate:** 30–60 minutes.

### M15 — Edit course

- **Goal:** Admin updates allowed course fields without changing its code.
- **Tasks**
  - [ ] Add update schema/service/route.
  - [ ] Make code read-only and test update behavior.
- **Files:** course schema/service/routes/tests, `CourseFormPage.jsx`.
- **Acceptance:** FR-CRS-04: course code cannot change after creation.
- **Estimate:** 30–45 minutes.

### M16 — Delete empty course

- **Goal:** Admin deletes only courses with no enrollments.
- **Tasks**
  - [ ] Enforce the enrollment guard in the service and return documented `409`.
  - [ ] Add confirmation dialog and success/error toast.
  - [ ] Test delete-empty and block-delete-enrolled cases.
- **Files:** course service/routes/tests, course detail/list pages, confirmation UI.
- **Acceptance:** FR-CRS-05: enrolled course deletion returns `409`; an empty course
  is deleted only after confirmation.
- **Estimate:** 30–45 minutes.

### M17 — Enroll student

- **Goal:** Admin enrolls an active student from the course page.
- **Tasks**
  - [ ] Add enrollment create endpoint and uniqueness/active-student checks.
  - [ ] Add student selector and refresh the enrollment table without page reload.
  - [ ] Test duplicate enrollment, inactive student, and missing records.
- **Files:** enrollment schema/service/routes/tests, enrollment API module,
  `CourseDetailPage.jsx`, student selector.
- **Acceptance:** Enroll updates the course table without a full reload; duplicate
  returns `409`; inactive students return `422` and are not offered.
- **Estimate:** 30–60 minutes.

### M18 — Unenroll student

- **Goal:** Admin removes an enrollment and its attendance/marks data.
- **Tasks**
  - [ ] Add transactional unenrollment with dependent-record cleanup.
  - [ ] State clearly in confirmation that attendance and marks will be deleted.
  - [ ] Test cascade behavior and cancel behavior.
- **Files:** enrollment service/route/tests, course detail page, confirmation UI.
- **Acceptance:** FR-ENR-04 confirmation clearly warns that the course's attendance
  and marks will be deleted.
- **Estimate:** 30–45 minutes.

### M19 — Dashboard statistic cards

- **Goal:** Admin sees the four required totals.
- **Tasks**
  - [ ] Add stats query and admin-only endpoint.
  - [ ] Add four cards and loading/error states.
  - [ ] Test that total students counts active students only.
- **Files:** dashboard service/routes/tests, `dashboard.js`, `DashboardPage.jsx`,
  stat card component.
- **Acceptance:** FR-DSH-01 cards show active students, courses, enrollments, and
  departments.
- **Estimate:** 30–60 minutes.

### M20 — Recently added students

- **Goal:** Add the latest five students to the dashboard.
- **Tasks**
  - [ ] Add recent-student data to the dashboard service response.
  - [ ] Render the five records and a sensible empty state.
  - [ ] Test ordering and active/inactive handling against the API spec.
- **Files:** dashboard service/tests, dashboard API/page and recent-student UI.
- **Acceptance:** FR-DSH-03: show the latest five students.
- **Estimate:** 20–40 minutes.

### M21 — Student profile portal

- **Goal:** A logged-in student sees their own profile only.
- **Tasks**
  - [ ] Add token-derived `GET /me/profile`.
  - [ ] Add student profile page and role-specific navigation.
  - [ ] Test admin/student access and ensure no client student ID is accepted.
- **Files:** `me` service/routes/tests, student API module,
  `MyProfilePage.jsx`, navigation.
- **Acceptance:** FR-PRT-01 and FR-PRT-05: profile is read-only and belongs only to
  the token's student; student data APIs derive identity from the token.
- **Estimate:** 30–45 minutes.

### M22 — Student course portal

- **Goal:** A student sees only their enrolled courses.
- **Tasks**
  - [ ] Add token-derived `GET /me/courses`.
  - [ ] Add course list page and no-course empty state.
  - [ ] Test one student's token cannot obtain another student's enrollments.
- **Files:** `me` service/routes/tests, `MyCoursesPage.jsx`, course API module.
- **Acceptance:** FR-PRT-02 and FR-PRT-05: student sees their own courses only.
- **Estimate:** 30–45 minutes.

### M23 — Change password

- **Goal:** A logged-in user changes their own password.
- **Tasks**
  - [ ] Add password-change schema/service/route with current-password check.
  - [ ] Add controlled form and field-level errors.
  - [ ] Test successful change, incorrect current password, and invalid new password.
- **Files:** auth schema/service/route/tests, auth API module,
  password change page/form, validators.
- **Acceptance:** FR-AUTH-06: valid new password works and old password stops
  working; incorrect current password is shown on that field.
- **Estimate:** 30–60 minutes.

### M24 — Attendance entry

- **Goal:** Admin marks and saves one course/date roster.
- **Tasks**
  - [ ] Add roster GET and all-or-nothing attendance upsert.
  - [ ] Reject future dates and students not actively enrolled.
  - [ ] Add course/date form, Present defaults, bulk actions, and reload behavior.
  - [ ] Test initial save, repeated save, invalid date, and invalid roster.
- **Files:** attendance model/schema/service/routes/tests,
  `attendance.js`, `AttendancePage.jsx`, roster controls.
- **Acceptance:** FR-ATT-01–03: defaults and bulk actions work; saved values reload;
  future date is rejected; saving again creates no duplicate rows.
- **Estimate:** 45–75 minutes.

### M25 — Admin attendance summary

- **Goal:** Admin sees per-student/course attendance totals and low status.
- **Tasks**
  - [ ] Add summary calculation, including zero classes.
  - [ ] Show one-decimal percentage and text-backed Low badge.
  - [ ] Test 0 classes, exactly 75%, and below 75%.
- **Files:** attendance service/tests, student detail API/page, summary component.
- **Acceptance:** FR-ATT-04: percentage is present/classes held; below 75% is Low;
  zero classes shows “No classes yet”, never `NaN`.
- **Estimate:** 30–45 minutes.

### M26 — Student attendance portal

- **Goal:** Student sees their own attendance summary.
- **Tasks**
  - [ ] Add token-derived `/me/attendance`.
  - [ ] Add student attendance page with no-classes state.
  - [ ] Test access is limited to the token's student.
- **Files:** `me` and attendance services/routes/tests,
  `MyAttendancePage.jsx`, attendance API module.
- **Acceptance:** FR-PRT-03 and FR-PRT-05: show only the student's own attendance.
- **Estimate:** 30–45 minutes.

### M27 — Marks entry

- **Goal:** Admin records one assessment's marks for a course roster.
- **Tasks**
  - [ ] Add marks roster and bulk upsert endpoint.
  - [ ] Validate assessment, maximum, and obtained marks atomically.
  - [ ] Add marks-entry UI and reload behavior.
  - [ ] Test valid save, negative, over-max, and invalid assessment.
- **Files:** marks model/schema/service/routes/tests, marks API module,
  `MarksPage.jsx`, form validation.
- **Acceptance:** FR-MRK-01–02: marks are entered per assessment; obtained marks
  must be from 0 through max, with invalid input rejected.
- **Estimate:** 45–75 minutes.

### M28 — Grade calculation

- **Goal:** Calculate course percentage and grade from entered assessments.
- **Tasks**
  - [ ] Implement percentage/grade as tested pure functions.
  - [ ] Display the result in the admin marks view.
  - [ ] Test every grade boundary and the no-marks case.
- **Files:** grade utility, marks service/tests, admin marks UI.
- **Acceptance:** FR-MRK-03 and `requirements.md` grade table; no marks yields
  null percentage/grade, displayed as “-”.
- **Estimate:** 30–45 minutes.

### M29 — Student marks portal

- **Goal:** Student sees their own assessment results and grades.
- **Tasks**
  - [ ] Add token-derived `/me/marks`.
  - [ ] Add student marks page and no-marks display.
  - [ ] Test that another student's marks cannot be requested.
- **Files:** `me`/marks services/routes/tests, `MyMarksPage.jsx`, marks API module.
- **Acceptance:** FR-MRK-04, FR-PRT-04, and FR-PRT-05: only the student's own marks
  and grades are visible.
- **Estimate:** 30–45 minutes.

### M30 — Core quality and handoff

- **Goal:** Verify Must/Should acceptance and make the app reproducible.
- **Tasks**
  - [ ] Complete deterministic seed data: five departments, one admin, 30 students
    (including two inactive), 10 courses, enrollments, attendance, and marks.
  - [ ] Complete at least 15 meaningful backend tests; run `pytest -q`.
  - [ ] Run frontend lint/build and the manual acceptance checklist.
  - [ ] Check keyboard access, labels, focus, contrast, and 360/768/1280 widths.
  - [ ] Finish README setup/demo instructions and include four screenshots.
  - [ ] Review docs packaging and update this plan's progress log.
- **Files:** backend/frontend tests and fixes, root README, project docs, `plan.md`.
- **Acceptance:** `pytest -q`, `npm run lint`, and `npm run build` pass; manual
  checks in `testing-and-acceptance.md` are recorded.
- **Estimate:** 60–90 minutes.

### M31 — Student sorting

- **Goal:** Add the selected sort options without breaking search, filters, or pages.
- **Tasks:** Add name/roll/semester sort API options; add UI control; test directions.
- **Files:** student schema/service/routes/tests and `StudentsListPage.jsx`.
- **Acceptance:** FR-STU-05 sorting by name, roll number, or semester.
- **Estimate:** 30–45 minutes.

### M32 — Student CSV export

- **Goal:** Export the current filtered student list.
- **Tasks:** Confirm columns/escaping; implement export for active filters; test CSV.
- **Files:** student service/routes/tests, student list API/UI.
- **Acceptance:** FR-STU-09 exports the current filtered list; confirm exact columns.
- **Estimate:** 30–60 minutes after export details are confirmed.

### M33 — Department chart

- **Goal:** Show students per department using plain CSS.
- **Tasks:** Add counts to the dashboard data; render accessible CSS bars; test empty
  department behavior.
- **Files:** dashboard service/tests, `DashboardPage.jsx`, chart CSS/component.
- **Acceptance:** FR-DSH-02 shows students-per-department bars without a chart library.
- **Estimate:** 30–45 minutes.

### M34 — Teacher role

- **Goal:** Add teacher access limited to assigned courses.
- **Tasks:** Confirm teacher creation/assignment rules; implement role and
  assignment; enforce assigned-course access; test unauthorized courses.
- **Files:** auth/course models and services, schemas/routes/tests, frontend
  navigation/pages, seed/docs.
- **Acceptance:** Teacher stretch behavior is not fully specified; do not start
  until the owner defines provisioning and permissions.
- **Estimate:** Blocked pending requirements.

### M35 — Marks report export

- **Goal:** Export a marks report.
- **Tasks:** Confirm format, columns, and filtering; implement export; verify output.
- **Files:** marks service/routes/tests and report UI/API.
- **Acceptance:** Define with owner before implementation.
- **Estimate:** Blocked pending requirements.

### M36 — Printable report card

- **Goal:** Provide a printable student report card.
- **Tasks:** Confirm fields and intended roles; build print layout; verify browser print.
- **Files:** student/marks/attendance data service if needed, report page and print CSS.
- **Acceptance:** Define with owner before implementation.
- **Estimate:** Blocked pending requirements.

### M37 — Dark mode

- **Goal:** Add a theme toggle using CSS design tokens.
- **Tasks:** Confirm persistence behavior; implement toggle; verify contrast and reload.
- **Files:** theme context/state, CSS tokens, app shell and relevant components.
- **Acceptance:** Define toggle/persistence with owner; preserve accessibility.
- **Estimate:** Blocked pending theme decision.

### M38 — URL-synced list state

- **Goal:** Preserve student search/filter/page state in the URL.
- **Tasks:** Read controls from query params; update URL on changes; test reload/back.
- **Files:** student list page and URL-state utility; focused frontend tests if available.
- **Acceptance:** Reload restores the current search/filter/page state.
- **Estimate:** 30–60 minutes.

### M39 — Flask-Migrate

- **Goal:** Add schema migration support.
- **Tasks:** Add approved dependency/configuration; create initial migration; test
  fresh setup and upgrade.
- **Files:** backend requirements/configuration/migrations and setup documentation.
- **Acceptance:** Fresh database and schema upgrade both complete successfully.
- **Estimate:** 30–60 minutes.

### M40 — Deployment

- **Goal:** Deploy to an owner-approved host.
- **Tasks:** Confirm hosts and persistence; configure secrets/CORS/build; deploy;
  smoke-test health, login, and role access.
- **Files:** backend/frontend deployment config and setup documentation.
- **Acceptance:** Deployment and database persistence criteria require owner approval.
- **Estimate:** Blocked pending target-host decision.

## Risks and open decisions

1. **UI specification missing:** `ui-ux-spec.md` is referenced by the guides but
   was not provided. The owner previously selected “provide”; obtain it before
   finalizing route and layout work.
2. **Two-day solo schedule:** all Must, Should, and Could items were selected.
   The workflow guide estimates about 11 hours for its suggested core milestones;
   splitting the work into single-feature slices adds review overhead, and the
   full selected scope likely exceeds two days. The owner must resolve whether
   the schedule can extend or whether features should be deferred.
3. **Teacher role:** provisioning, course assignment, and exact permissions need
   definition.
4. **Exports/report card:** marks report format, CSV columns, report-card fields,
   and intended viewers need definition.
5. **Dark mode:** toggle placement and persistence need definition.
6. **Deployment:** host and public/private access need definition; deployment is
   outside the local-development goal.
7. **Documentation packaging:** source guides currently sit beside this plan;
   confirm whether they should be copied into the required `docs/` folder.
8. **Seed safety:** `seed.py` resets the database; use only for local demo data.

## Progress log

- **Planning:** Read all provided workflow, requirements, API, schema, setup,
  backend, frontend, and testing documents.
- **Current status:** Plan only; no application code has been written.
- **Next:** Owner reviews this smaller-slice plan and provides the missing UI spec.
  After approval, begin M0 only, demonstrate it, and wait for approval before M1.
