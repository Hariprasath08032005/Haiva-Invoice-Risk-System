"""Idempotent seed script for original Haiva sample datasets."""

import sys
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select

# Ensure backend/ is on sys.path when running from backend/ or project root
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.connection import SessionLocal
from app.models.bank_change_history import BankChangeHistory
from app.models.historical_invoice import HistoricalInvoice
from app.models.invoice import Invoice
from app.models.purchase_order import PurchaseOrder
from app.models.supplier import Supplier
from app.models.supplier_transaction import SupplierTransaction


def seed_data() -> None:
    """Insert original sample records idempotently within a single transaction."""
    stats = {"inserted": 0, "skipped": 0, "failed": 0}
    db = SessionLocal()

    try:
        # 1. Suppliers (3 records)
        suppliers_data = [
            {
                "supplier_code": "SUP001",
                "name": "ABC Technologies",
                "tax_id": "33ABCDE1234F1Z5",
                "email": "abc@example.com",
                "ifsc": "TEST0001234",
                "status": "Active",
                "bank_account_last4": None,
            },
            {
                "supplier_code": "SUP002",
                "name": "XYZ Solutions",
                "tax_id": "33XYZDE5678F1Z2",
                "email": "xyz@example.com",
                "ifsc": "TEST0005678",
                "status": "Active",
                "bank_account_last4": None,
            },
            {
                "supplier_code": "SUP003",
                "name": "Global Systems",
                "tax_id": "33GLODE9876F1Z3",
                "email": "global@example.com",
                "ifsc": "TEST0009876",
                "status": "Pending",
                "bank_account_last4": None,
            },
        ]

        supplier_map = {}
        for item in suppliers_data:
            existing = db.execute(
                select(Supplier).where(Supplier.supplier_code == item["supplier_code"])
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
                supplier_map[item["supplier_code"]] = existing.id
            else:
                obj = Supplier(**item)
                db.add(obj)
                db.flush()
                stats["inserted"] += 1
                supplier_map[item["supplier_code"]] = obj.id

        # 2. Purchase Orders (3 records)
        pos_data = [
            {
                "po_number": "PO-2026-101",
                "supplier_code": "SUP001",
                "item_name": "Laptop",
                "quantity": 2,
                "unit_price": Decimal("5000.00"),
                "subtotal": Decimal("10000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("1800.00"),
                "total_amount": Decimal("11800.00"),
                "currency": "INR",
                "order_date": date(2026, 12, 14),
                "status": "Approved",
            },
            {
                "po_number": "PO-2026-102",
                "supplier_code": "SUP002",
                "item_name": "Monitor",
                "quantity": 3,
                "unit_price": Decimal("8000.00"),
                "subtotal": Decimal("24000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("4320.00"),
                "total_amount": Decimal("28320.00"),
                "currency": "INR",
                "order_date": date(2026, 12, 14),
                "status": "Approved",
            },
            {
                "po_number": "PO-2026-103",
                "supplier_code": "SUP003",
                "item_name": "Keyboard",
                "quantity": 5,
                "unit_price": Decimal("1000.00"),
                "subtotal": Decimal("5000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("900.00"),
                "total_amount": Decimal("5900.00"),
                "currency": "INR",
                "order_date": date(2026, 12, 15),
                "status": "Approved",
            },
        ]

        for item in pos_data:
            existing = db.execute(
                select(PurchaseOrder).where(PurchaseOrder.po_number == item["po_number"])
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
            else:
                sup_id = supplier_map[item.pop("supplier_code")]
                db.add(PurchaseOrder(supplier_id=sup_id, **item))
                stats["inserted"] += 1

        # 3. Invoices (3 records)
        invoices_data = [
            {
                "invoice_number": "INV-2026-001",
                "supplier_code": "SUP001",
                "po_number": "PO-2026-101",
                "item_name": "Laptop",
                "quantity": 2,
                "unit_price": Decimal("5000.00"),
                "subtotal": Decimal("10000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("1800.00"),
                "amount": Decimal("11800.00"),
                "currency": "INR",
                "invoice_date": date(2026, 12, 15),
                "status": "Submitted",
            },
            {
                "invoice_number": "INV-2026-002",
                "supplier_code": "SUP002",
                "po_number": "PO-2026-102",
                "item_name": "Monitor",
                "quantity": 3,
                "unit_price": Decimal("8000.00"),
                "subtotal": Decimal("24000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("4320.00"),
                "amount": Decimal("28320.00"),
                "currency": "INR",
                "invoice_date": date(2026, 12, 15),
                "status": "Submitted",
            },
            {
                "invoice_number": "INV-2026-003",
                "supplier_code": "SUP003",
                "po_number": "PO-2026-103",
                "item_name": "Keyboard",
                "quantity": 5,
                "unit_price": Decimal("1000.00"),
                "subtotal": Decimal("5000.00"),
                "tax_rate": Decimal("18.00"),
                "tax_amount": Decimal("900.00"),
                "amount": Decimal("5900.00"),
                "currency": "INR",
                "invoice_date": date(2026, 12, 16),
                "status": "Submitted",
            },
        ]

        for item in invoices_data:
            existing = db.execute(
                select(Invoice).where(Invoice.invoice_number == item["invoice_number"])
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
            else:
                sup_id = supplier_map[item.pop("supplier_code")]
                db.add(Invoice(supplier_id=sup_id, **item))
                stats["inserted"] += 1

        # 4. Supplier Transactions (5 records)
        txns_data = [
            ("TXN001", "SUP001", date(2026, 10, 1), "Payment", Decimal("25000.00"), "INR", "PO-2026-081", "Completed"),
            ("TXN002", "SUP001", date(2026, 10, 15), "Payment", Decimal("18000.00"), "INR", "PO-2026-085", "Completed"),
            ("TXN003", "SUP001", date(2026, 11, 5), "Payment", Decimal("32000.00"), "INR", "PO-2026-090", "Completed"),
            ("TXN004", "SUP002", date(2026, 10, 10), "Payment", Decimal("15000.00"), "INR", "PO-2026-082", "Completed"),
            ("TXN005", "SUP003", date(2026, 11, 12), "Payment", Decimal("12000.00"), "INR", "PO-2026-091", "Pending"),
        ]

        for ref, sup_code, dt, ttype, amt, curr, po_ref, st in txns_data:
            existing = db.execute(
                select(SupplierTransaction).where(SupplierTransaction.transaction_ref == ref)
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
            else:
                db.add(
                    SupplierTransaction(
                        transaction_ref=ref,
                        supplier_id=supplier_map[sup_code],
                        invoice_number=po_ref,
                        amount=amt,
                        currency=curr,
                        transaction_type=ttype,
                        status=st,
                        transaction_date=datetime(dt.year, dt.month, dt.day, tzinfo=timezone.utc),
                    )
                )
                stats["inserted"] += 1

        # 5. Bank Change History (2 records)
        bch_data = [
            {
                "supplier_code": "SUP001",
                "changed_at": datetime(2026, 11, 20, tzinfo=timezone.utc),
                "previous_account_last4": "1234",
                "new_account_last4": "9012",
                "previous_ifsc": "TEST0001111",
                "new_ifsc": "TEST0001234",
                "change_reason": "Account update",
                "verified": "Pending",
            },
            {
                "supplier_code": "SUP002",
                "changed_at": datetime(2026, 11, 25, tzinfo=timezone.utc),
                "previous_account_last4": "5678",
                "new_account_last4": "5678",
                "previous_ifsc": "TEST0005678",
                "new_ifsc": "TEST0005678",
                "change_reason": "No major change recorded",
                "verified": "Pending",
            },
        ]

        for item in bch_data:
            sup_id = supplier_map[item["supplier_code"]]
            existing = db.execute(
                select(BankChangeHistory).where(
                    BankChangeHistory.supplier_id == sup_id,
                    BankChangeHistory.new_account_last4 == item["new_account_last4"],
                    BankChangeHistory.changed_at == item["changed_at"],
                )
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
            else:
                db.add(
                    BankChangeHistory(
                        supplier_id=sup_id,
                        previous_account_last4=item["previous_account_last4"],
                        new_account_last4=item["new_account_last4"],
                        previous_ifsc=item["previous_ifsc"],
                        new_ifsc=item["new_ifsc"],
                        change_reason=item["change_reason"],
                        verified=item["verified"],
                        changed_at=item["changed_at"],
                    )
                )
                stats["inserted"] += 1

        # 6. Historical Invoices (4 records)
        hist_data = [
            ("INV-2026-001", "SUP001", date(2026, 12, 15), Decimal("11800.00"), "INR", "Previously Recorded"),
            ("INV-2026-002", "SUP002", date(2026, 12, 15), Decimal("28320.00"), "INR", "Previously Recorded"),
            ("INV-2026-003", "SUP003", date(2026, 12, 16), Decimal("5900.00"), "INR", "Previously Recorded"),
            ("INV-2026-004", "SUP001", date(2026, 12, 10), Decimal("15000.00"), "INR", "Processed"),
        ]

        for inv_num, sup_code, inv_dt, amt, curr, p_status in hist_data:
            sup_id = supplier_map[sup_code]
            existing = db.execute(
                select(HistoricalInvoice).where(
                    HistoricalInvoice.invoice_number == inv_num,
                    HistoricalInvoice.supplier_id == sup_id,
                )
            ).scalar_one_or_none()
            if existing:
                stats["skipped"] += 1
            else:
                db.add(
                    HistoricalInvoice(
                        invoice_number=inv_num,
                        supplier_id=sup_id,
                        amount=amt,
                        currency=curr,
                        invoice_date=inv_dt,
                        payment_status=p_status,
                    )
                )
                stats["inserted"] += 1

        db.commit()
    except Exception as exc:
        db.rollback()
        stats["failed"] += 1
        print(f"Seed failed: {exc}")
        raise
    finally:
        db.close()

    print(
        f"Seed complete -> inserted: {stats['inserted']}, "
        f"skipped: {stats['skipped']}, failed: {stats['failed']}"
    )


if __name__ == "__main__":
    seed_data()
