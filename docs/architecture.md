# System Architecture

## High-Level Overview

```text
+-------------------+       REST / JSON       +-------------------+
|  Next.js Frontend | <---------------------> |  FastAPI Backend  |
|  (localhost:3000) |   CORS Restricted       |  (127.0.0.1:8000) |
+-------------------+                         +---------+---------+
                                                        |
                                   +--------------------+--------------------+
                                   |                                         |
                                   v                                         v
                       +-----------------------+                 +-----------------------+
                       |  PostgreSQL 17.12     |                 | Haiva Enterprise AI   |
                       |  (invoice_risk_db)    |                 | (Coordinator +        |
                       |  SQLAlchemy + Alembic |                 |  2 Specialist Agents) |
                       +-----------------------+                 +-----------------------+
```

## Workflows

1. **Invoice Verification:** FastAPI exposes `invoices` joined with `purchase_orders` (`po_number`) and `historical_invoices` (`/duplicate-check`), distinguishing `not_verified` from `possible_duplicate` without assuming prior payment.
2. **Supplier Verification:** FastAPI exposes `suppliers`, `supplier_transactions`, `bank_change_history` (masked to last 4 digits), and `supplier_documents`.
3. **Haiva AI Orchestration:** `HaivaIntegrationService` creates sessions (`POST /v1/session` with `agent_id`) and sends messages (`POST /v1/chat` with `agentId` and `contentType: "Json"`), keeping all API keys in `backend/.env`.
4. **Investigation Persistence:** Consolidated Coordinator reports from `/chat` can be saved via `POST /api/v1/investigations` into `risk_investigations`.
5. **Human Governance:** Saved investigations support two sequential demo-level review stages (`POST /finance-review` followed by `POST /second-person-review` by a different reviewer). Payment approval and execution are intentionally not implemented.
