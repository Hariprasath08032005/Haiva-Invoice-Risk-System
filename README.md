# AI-Powered Invoice & Supplier Risk Verification System

An enterprise hackathon prototype for automating invoice verification, supplier risk assessment, and human-governed investigation tracking using **Next.js**, **FastAPI**, **PostgreSQL**, and **Haiva Enterprise AI** agents.

> **Demo Notice:** This application is configured for local hackathon demonstration (`AUTH_MODE=demo`). It is **not** production-ready, reviewer identities are manually entered (not authenticated), and payment approval/execution is not supported.

## Key Features

- **Invoice Verification:** Line-item, tax, and PO matching (`PO-2026-101`), plus historical duplicate detection (`not_verified` vs `possible_duplicate`).
- **Supplier Risk Verification:** Supplier master profile, transaction history, masked bank-change history (`****1234` → `****9012`), and supporting document register.
- **Haiva AI Orchestration:** Interactive chat with `Risk Investigation Coordinator`, `Invoice Verification`, and `Supplier Risk Verification` agents.
- **Report Persistence & Governance:** Save consolidated Coordinator reports to PostgreSQL (`risk_investigations`) and record demo-level **Finance Review** and **Second-Person Review**.

## Technology Stack

- **Frontend:** Next.js 16.5.2 (App Router), React, TypeScript, Tailwind CSS
- **Backend:** Python 3.14.2, FastAPI, Pydantic v2, `httpx`
- **Database:** PostgreSQL 17.12 (`invoice_risk_db`), SQLAlchemy 2.x, `psycopg` v3, Alembic
- **AI Platform:** Haiva Enterprise AI (`coordinator`, `invoice`, `supplier` agents)

## Project Folder Structure

```text
Haiva-Invoice-Risk-System/
├── backend/
│   ├── alembic/                 # Database migrations (head: 54a595aee384)
│   ├── app/
│   │   ├── api/v1/endpoints/    # suppliers, invoices, investigations, haiva
│   │   ├── core/                # config.py, auth.py, rate_limit.py
│   │   ├── database/            # base.py, connection.py
│   │   ├── models/              # 8 SQLAlchemy 2.x ORM models
│   │   ├── schemas/             # Pydantic v2 request/response schemas
│   │   ├── services/            # haiva_service.py
│   │   └── main.py              # FastAPI app & CORS
│   ├── scripts/seed_sample_data.py
│   ├── tests/                   # test_api_v1.py, test_haiva_service.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/                 # /, /invoices, /suppliers, /investigations, /chat
│       ├── components/          # DashboardShell, StatusBadge
│       ├── services/            # api.ts, invoiceService, supplierService, investigationService, haivaService
│       └── types/               # risk.ts, haiva.ts
└── docs/                        # ARCHITECTURE.md, SECURITY.md, HACKATHON_DEMO.md, TEST_REPORT.md
```

## Local Setup & Running

### 1. PostgreSQL & Backend
1. Ensure PostgreSQL is running with database `invoice_risk_db`.
2. Copy `backend/.env.example` to `backend/.env` and fill in your local `DATABASE_URL` and Haiva credentials (never commit `.env`).
3. Run migrations and seed sample data:
   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   alembic upgrade head
   python scripts/seed_sample_data.py
   uvicorn app.main:app --reload
   ```
   Backend runs at `http://127.0.0.1:8000` (Swagger UI at `/docs`).

### 2. Frontend
1. Ensure `frontend/.env.local` contains `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`.
2. Start the Next.js dev server:
   ```powershell
   cd frontend
   npm run dev
   ```
   Frontend runs at `http://localhost:3000`.

## Available API Endpoint Groups
- **System & DB:** `GET /`, `GET /health`, `GET /api/v1/database/health`
- **Suppliers:** `GET /api/v1/suppliers`, `GET /api/v1/suppliers/{id}`, `/transactions`, `/bank-history`, `/documents`
- **Invoices:** `GET /api/v1/invoices`, `GET /api/v1/invoices/{id}`, `/purchase-order`, `/duplicate-check`
- **Investigations & Governance:** `GET/POST /api/v1/investigations`, `GET /api/v1/investigations/{id}`, `POST /finance-review`, `POST /second-person-review`
- **Haiva AI:** `GET /api/v1/haiva/status`, `POST /api/v1/haiva/sessions`, `POST /api/v1/haiva/chat`
