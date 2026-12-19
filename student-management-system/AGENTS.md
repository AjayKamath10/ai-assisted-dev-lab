# Student Management System Contributor Guide

Follow the project specifications in `docs/` and the milestones in `plan.md`.
Do not add behavior, roles, dependencies, or scope that those documents do not require.

## Backend

- Follow `docs/backend-guidelines.md`: thin routes, Marshmallow validation,
  service-layer rules, SQLAlchemy ORM, and the specified JSON response envelopes.
- Enforce authentication, role checks, validation, and ownership on the API.
- Read secrets from `backend/.env`; never commit `.env`, passwords, tokens, or the database.
- Run backend tests from `backend/` with `pytest -q`.

## Frontend

- Follow `docs/frontend-guidelines.md`: React JavaScript, plain CSS, accessible
  controls, API calls in `src/api/`, and loading/error/empty/success states.
- Match the API contract and validation messages in `docs/`.
- Never put secrets in frontend code or trust UI-only authorization.
- Run `npm run lint` and `npm run build` from `frontend/`.

## Workflow

- Implement one vertical slice at a time and verify it before moving on.
- Add focused tests for behavior being introduced.
- Keep changes within `backend/`, `frontend/`, this project's `docs/`, and project-root files.
- Do not commit generated databases, `.env` files, virtual environments, or `node_modules/`.
