# System Architecture

## Overview

The **AI-Powered Invoice & Supplier Risk Verification System** follows a layered architecture separating the user interface, API orchestration, relational persistence, and AI agent workflows.

```text
+-------------------+       REST / JSON       +-------------------+
|  Next.js Frontend | <---------------------> |  FastAPI Backend  |
|  (React, TS, TW)  |                         |  (Python, Pydantic)|
+-------------------+                         +---------+---------+
                                                        |
                                   +--------------------+--------------------+
                                   |                                         |
                                   v                                         v
                       +-----------------------+                 +-----------------------+
                       |  PostgreSQL Database  |                 | Haiva Enterprise AI   |
                       |  (SQLAlchemy/Alembic) |                 | (Existing Agents)     |
                       +-----------------------+                 +-----------------------+
```

## Components

1. **Next.js Frontend (`frontend/`)**
   - Provides the dashboard for reviewing invoices, supplier risk profiles, and consolidated investigation reports.
   - Communicates exclusively with the FastAPI backend via REST APIs.

2. **FastAPI Backend (`backend/`)**
   - Exposes RESTful endpoints validated with Pydantic.
   - Enforces security rules (e.g., masking bank account numbers to show only the last four digits).
   - Coordinates database reads/writes and delegates AI investigations to Haiva.

3. **PostgreSQL Database (`PostgreSQL 17.12`, database `invoice_risk_db`)**
   - Stores application state, persisted verification results, and audit logs using SQLAlchemy 2.x models (`backend/app/database/base.py`), `psycopg` v3 driver, and Alembic migrations (`backend/alembic/`).

4. **Haiva Enterprise AI Platform (External / Existing)**
   - Houses the pre-built and tested agents:
     - `Invoice Verification Agent`
     - `Supplier Risk Verification Agent`
     - `Risk Investigation Coordinator`
   - Connected to configured data sources (`SupplierData`, `InvoiceData`, `PurchaseOrderData`, `SupplierTransactions`, `BankChangeHistory`, `HistoricalInvoiceData`, and Google Drive supporting-document register).
   - *Note: Backend integration is currently a placeholder until the Haiva API endpoint, authentication method, and request/response schemas are confirmed.*
