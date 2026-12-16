# Proposed API Contract

> **Status:** All endpoints below are **PROPOSED** and **NOT YET IMPLEMENTED** (except `/` and `/health` in Phase 1).

## Implemented (Phase 1)

| Method | Path | Description | Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Service metadata | Implemented |
| `GET` | `/health` | Health check | Implemented |

## Proposed (Future Phases)

### Invoices
- `GET /api/v1/invoices` — List invoices with verification status. *(Proposed)*
- `GET /api/v1/invoices/{invoice_id}` — Get invoice details and verification findings. *(Proposed)*
- `POST /api/v1/invoices/{invoice_id}/verify` — Trigger Haiva Invoice Verification & Risk Investigation. *(Proposed)*

### Suppliers
- `GET /api/v1/suppliers` — List suppliers with risk scores. *(Proposed)*
- `GET /api/v1/suppliers/{supplier_id}` — Get supplier risk profile (bank account numbers masked to last 4 digits). *(Proposed)*

### Investigations
- `GET /api/v1/investigations/{investigation_id}` — Retrieve consolidated investigation report from Haiva Risk Investigation Coordinator. *(Proposed)*
