# Hackathon Demo Guide

## Sample Data
- **Invoice:** `INV-2026-001` (`SUP001`, `PO-2026-101`, `Laptop`, qty `2`, `5,000 INR`, subtotal `10,000 INR`, 18% GST `1,800 INR`, total `11,800 INR`, status `Submitted`).
- **Supplier:** `SUP001` (`ABC Technologies`, GSTIN `33ABCDE1234F1Z5`, IFSC `TEST0001234`, `Active`).

## Step-by-Step Demo Sequence
1. **Overview (`/`):** Confirm live counts from PostgreSQL (3 Suppliers, 3 Invoices).
2. **Invoices (`/invoices`):** Click `INV-2026-001` to view `PO-2026-101` comparison (`Approved`) and Historical Duplicate Check (`possible_duplicate`, `Previously Recorded`).
3. **Suppliers (`/suppliers`):** Click `SUP001` to view 3 completed transactions (`INR 75,000` total), masked bank change `BCH001` (`****1234` → `****9012`, `Not Verified` / `Pending`), and empty supporting documents.
4. **AI Investigation Chat (`/chat`):**
   - Select `Risk Investigation Coordinator` and ask to investigate `INV-2026-001` and `SUP001`.
   - Follow the interactive prompts (`1` for Invoice Verification, then `yes` for Supplier Risk Verification, then request the consolidated report).
   - Click **Save Investigation Report** to persist it to PostgreSQL.
5. **Risk Investigations (`/investigations`):** View the saved High-risk report, record a **Finance Review** (e.g. `Alice`, `reviewed`), and then record a **Second-Person Review** with a different name (e.g. `Bob`, `requires_follow_up`).
