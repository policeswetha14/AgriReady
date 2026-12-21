# AgriReady

AgriReady is an MVP agricultural scheme eligibility recommendation system.

## Stack

- Next.js, React and TypeScript frontend
- FastAPI, Pydantic and SQLAlchemy backend
- SQLite for local development and PostgreSQL/Supabase-compatible SQLAlchemy configuration
- Deterministic condition-level eligibility engine

## Run locally

Backend:

```powers
cd backend
py -3.12 -m venv .venv312
.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```powers
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

The backend runs at `http://localhost:8000`. Demo accounts are created locally:

- Administrator: `admin@agriready.local`
- Password: `Admin@12345`

## Verification and safety

Scheme records must be independently verified against official government sources. Demo and placeholder entries are explicitly labelled and must not be presented as official eligibility determinations. The recommendation result is a transparent aid, not a guarantee of approval.

For production database usage, set `DATABASE_URL` to a PostgreSQL/Supabase connection string.
