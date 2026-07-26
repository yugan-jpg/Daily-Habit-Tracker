# Streaks

A local-first, single-user habit tracker built with React, FastAPI, and SQLite. The database is seeded with three example habits and 60 days of history the first time the backend starts.

## Run it locally

Open two terminals from this project folder.

**Backend** (Python 3.10+):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at `http://localhost:8000`; its SQLite database is `backend/streaks.db`.

**Frontend** (Node 18+):

```powershell
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (normally `http://localhost:5173`).

## Notifications

When notification permission is granted, the browser schedules each remaining reminder for today. Keeping the app open is required because this deliberately uses the browser Notifications API only—there is no push service or server worker. Clicking a notification focuses the tab and scrolls to the relevant habit.

## Streaks

Daily and weekday habits count consecutive due periods. One missed due period can be forgiven per calendar week when **One grace day per week** is enabled (the default); two or more missed due periods in the same week break the streak. `X / week` habits count consecutive calendar weeks in which the target number of check-ins was met. Current and longest calculations live in `backend/streaks.py`, with pytest coverage in `backend/tests/test_streaks.py`.

## Data

Use **Export data** in the sidebar to download habits and all check-in history as JSON. Archive hides a habit while keeping its history; delete permanently removes it and its history.
