# Security Documentation

## Current Demo Security Controls
- **Secrets Isolation:** `HAIVA_API_KEY`, `HAIVA_P_KEY`, and `DATABASE_URL` are stored in `backend/.env` (gitignored) and never exposed to `frontend/`.
- **Bank Account Masking:** Only last-4 digits (`bank_account_last4`, `previous_account_last4`, `new_account_last4`) are stored and returned as `****1234`.
- **SQL Injection Protection:** All queries use SQLAlchemy 2.x ORM / parameterized `select()` statements.
- **CORS:** Restricted to `http://localhost:3000` and `http://127.0.0.1:3000`.
- **Rate Limiting:** `InMemoryRateLimiter` protects `POST /api/v1/haiva/sessions` and `POST /api/v1/haiva/chat` (default `30` requests per `60` seconds, returning `HTTP 429`).
- **Raw Response Restriction:** `HAIVA_INCLUDE_RAW_RESPONSE=false` by default, omitting upstream `raw` metadata.
- **Production Guard:** `Settings` raises `ValueError` if `APP_ENV=production` is combined with `AUTH_MODE=demo`.

## Known Limitations (Not Production-Ready)
1. **No API Authentication:** `AUTH_MODE=demo` is active for local hackathon testing; `require_actor()` in `backend/app/core/auth.py` must be wired to real JWT/OAuth2 + RBAC before production.
2. **Unauthenticated Reviewer Identity:** `reviewer_name` on finance and second-person review endpoints is manually entered in the UI and is not a verified identity.
3. **In-Memory Rate Limiter:** Single-process only; production multi-worker deployments require distributed rate limiting (e.g., Redis).
