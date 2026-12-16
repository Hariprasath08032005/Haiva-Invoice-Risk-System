# AI-Powered Invoice & Supplier Risk Verification System

An enterprise AI-powered Invoice and Supplier Risk Verification System built for a hackathon, integrating a Next.js frontend, FastAPI backend, PostgreSQL database, and existing Haiva Enterprise AI agents.

## Project Objective

Automate and streamline invoice verification, supplier risk assessment, and investigation coordination by combining structured enterprise data with Haiva AI agents (`Invoice Verification Agent`, `Supplier Risk Verification Agent`, and `Risk Investigation Coordinator`).

## Technology Stack

- **Frontend:** Next.js, React.js, TypeScript, Tailwind CSS
- **Backend:** Python, FastAPI, Pydantic, REST APIs
- **Database:** PostgreSQL, SQLAlchemy, Alembic migrations
- **AI Integration:** Haiva Enterprise AI platform

## Project Folder Structure

```text
Haiva-Invoice-Risk-System/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── api/
│   │   ├── services/
│   │   └── database/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
├── docs/
│   ├── architecture.md
│   ├── api-contract.md
│   └── development-progress.md
├── .gitignore
└── README.md
```

## Running the Backend

1. **Create your local environment file** (never commit `backend/.env` to Git):
   - Copy `backend/.env.example` to `backend/.env`.
   - Replace `YOUR_PASSWORD` in `DATABASE_URL` with your local PostgreSQL `postgres` password:
     ```env
     DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/invoice_risk_db
     ```
   - *Note:* If your password contains special URL characters (such as `@`, `:`, `/`, `#`, `?`, `%`), URL-encode them (e.g., `@` becomes `%40`).

2. **Activate the virtual environment and start FastAPI:**
   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload
   ```

3. **Verify endpoints:**
   - Root: `http://127.0.0.1:8000/`
   - Health check: `http://127.0.0.1:8000/health`
   - Database health check: `http://127.0.0.1:8000/api/v1/database/health`
   - Interactive API docs: `http://127.0.0.1:8000/docs`

## Current Development Status

- **Phase 1 (Completed):** Environment inspection, project foundation, minimal FastAPI app (`/` and `/health`), Haiva integration placeholder, and initial documentation.
- **Phase 2 (Completed):** Python `.venv` setup, dependencies installed, SQLAlchemy 2.x + `psycopg` 3 configuration, `/api/v1/database/health` endpoint, and Alembic initialization.

## Future Phases

- **Phase 3:** Database schema design (SQLAlchemy models + Alembic migrations) and core REST APIs.
- **Phase 4:** Haiva Enterprise AI platform integration (once API endpoint and auth details are confirmed).
- **Phase 5:** Next.js frontend initialization and dashboard UI.
