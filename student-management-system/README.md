# Student Management System

A React frontend and Flask REST API for managing students, courses, attendance, and marks.

## Requirements

- Python 3.11 or newer
- Node.js 20 or newer (includes npm)

## Run locally

### Backend

From the project directory, open a terminal and run:

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `SECRET_KEY` and `JWT_SECRET_KEY` in `backend/.env` to private random values. Then initialize the local demo database and start the API:

```powershell
python seed.py
python run.py
```

> **Warning:** `python seed.py` drops and recreates the local database. Use it only for a disposable demo database.

The API runs at `http://127.0.0.1:5000`; its health endpoint is `/api/v1/health`.

### Frontend

Open a second terminal from the project directory:

```powershell
Set-Location frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

Open `http://localhost:5173`. The frontend's API URL defaults to `http://localhost:5000/api/v1`.

## Local demo accounts

Run the backend seed command before using these accounts:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sms.test` | `Admin@123` |
| Student | `asha.rao@sms.test` | `Student@123` |

These are local demo credentials only. Do not use them in production.

## Tests

Run backend tests from `backend/` with the virtual environment active:

```powershell
pytest -q
```
