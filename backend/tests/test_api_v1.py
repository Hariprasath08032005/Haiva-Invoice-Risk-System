"""Tests for Phase 4 REST APIs and live PostgreSQL database health."""

import unittest
from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.models.bank_change_history import BankChangeHistory
from app.models.historical_invoice import HistoricalInvoice
from app.models.invoice import Invoice
from app.models.purchase_order import PurchaseOrder
from app.models.risk_investigation import RiskInvestigation
from app.models.supplier import Supplier
from app.models.supplier_document import SupplierDocument
from app.models.supplier_transaction import SupplierTransaction


class TestDatabaseHealth(unittest.TestCase):
    """Verify live PostgreSQL connection via /api/v1/database/health."""

    def test_live_database_health(self):
        client = TestClient(app)
        response = client.get("/api/v1/database/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "connected", "database": "invoice_risk_db"},
        )


class TestApiV1Endpoints(unittest.TestCase):
    """Test all Phase 4 API v1 endpoints using an isolated in-memory database."""

    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=cls.engine)
        cls.TestingSessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=cls.engine
        )

        db = cls.TestingSessionLocal()
        try:
            sup1 = Supplier(
                supplier_code="SUP001",
                name="Acme Industrial Ltd",
                tax_id="GSTIN12345",
                country="IN",
                status="active",
                risk_score=None,
                bank_name="HDFC Bank",
                bank_account_last4="4321",
            )
            sup2 = Supplier(
                supplier_code="SUP002",
                name="Beta Logistics",
                status="active",
                bank_account_last4="9988",
            )
            db.add_all([sup1, sup2])
            db.flush()

            po1 = PurchaseOrder(
                po_number="PO-2026-001",
                supplier_id=sup1.id,
                total_amount=Decimal("15000.00"),
                currency="USD",
                order_date=date(2026, 1, 10),
                status="approved",
            )
            db.add(po1)

            inv1 = Invoice(
                invoice_number="INV-2026-001",
                supplier_id=sup1.id,
                po_number="PO-2026-001",
                amount=Decimal("15000.00"),
                currency="USD",
                invoice_date=date(2026, 1, 15),
                status="pending",
            )
            inv2 = Invoice(
                invoice_number="INV-2026-002",
                supplier_id=sup2.id,
                po_number=None,
                amount=Decimal("500.00"),
                currency="USD",
                status="pending",
            )
            db.add_all([inv1, inv2])
            db.flush()

            db.add(
                SupplierTransaction(
                    transaction_ref="TXN-001",
                    supplier_id=sup1.id,
                    invoice_number="INV-2026-001",
                    amount=Decimal("15000.00"),
                    currency="USD",
                    transaction_type="payment",
                )
            )
            db.add(
                BankChangeHistory(
                    supplier_id=sup1.id,
                    previous_account_last4="1111",
                    new_account_last4="4321",
                    bank_name="HDFC Bank",
                    change_reason="Account migration",
                    verified="pending",
                )
            )
            db.add(
                SupplierDocument(
                    supplier_id=sup1.id,
                    document_name="Tax_Cert_2026.pdf",
                    document_type="tax_certificate",
                    external_file_id="gdrive-abc-123",
                    verification_status="verified",
                )
            )
            db.add(
                HistoricalInvoice(
                    invoice_number="INV-2026-001",
                    supplier_id=sup1.id,
                    amount=Decimal("15000.00"),
                    currency="USD",
                    payment_status="paid",
                )
            )
            db.add(
                RiskInvestigation(
                    investigation_code="INVG-2026-001",
                    invoice_id=inv1.id,
                    supplier_id=sup1.id,
                    overall_risk_level="medium",
                    risk_score=None,
                    summary="Consolidated Haiva investigation report.",
                    recommendation="manual_review",
                    status="completed",
                )
            )
            db.commit()
        finally:
            db.close()

    def setUp(self):
        def override_get_db():
            db = self.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_suppliers_list_and_detail_with_masking(self):
        res = self.client.get("/api/v1/suppliers?skip=0&limit=10")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["total"], 2)
        self.assertEqual(data["items"][0]["masked_bank_account"], "****4321")

        detail = self.client.get("/api/v1/suppliers/1")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["supplier_code"], "SUP001")
        self.assertEqual(detail.json()["masked_bank_account"], "****4321")

    def test_supplier_404(self):
        res = self.client.get("/api/v1/suppliers/9999")
        self.assertEqual(res.status_code, 404)

    def test_invoices_list_detail_and_po_lookup(self):
        res = self.client.get("/api/v1/invoices")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["total"], 2)

        detail = self.client.get("/api/v1/invoices/1")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["invoice_number"], "INV-2026-001")

        po = self.client.get("/api/v1/invoices/1/purchase-order")
        self.assertEqual(po.status_code, 200)
        self.assertEqual(po.json()["po_number"], "PO-2026-001")

        missing_inv = self.client.get("/api/v1/invoices/9999")
        self.assertEqual(missing_inv.status_code, 404)

    def test_supplier_history_endpoints(self):
        txns = self.client.get("/api/v1/suppliers/1/transactions")
        self.assertEqual(txns.status_code, 200)
        self.assertEqual(txns.json()["total"], 1)

        bank = self.client.get("/api/v1/suppliers/1/bank-history")
        self.assertEqual(bank.status_code, 200)
        self.assertEqual(bank.json()["items"][0]["masked_previous_account"], "****1111")
        self.assertEqual(bank.json()["items"][0]["masked_new_account"], "****4321")

        docs = self.client.get("/api/v1/suppliers/1/documents")
        self.assertEqual(docs.status_code, 200)
        self.assertEqual(docs.json()["total"], 1)

    def test_duplicate_check(self):
        # Invoice 1 has a paid historical match
        dup = self.client.get("/api/v1/invoices/1/duplicate-check")
        self.assertEqual(dup.status_code, 200)
        self.assertTrue(dup.json()["has_matching_records"])
        self.assertEqual(
            dup.json()["duplicate_assessment_status"],
            "possible_duplicate_with_paid_history",
        )

        # Invoice 2 belongs to supplier 2 which has no historical records
        not_verified = self.client.get("/api/v1/invoices/2/duplicate-check")
        self.assertEqual(not_verified.status_code, 200)
        self.assertFalse(not_verified.json()["has_matching_records"])
        self.assertEqual(not_verified.json()["duplicate_assessment_status"], "not_verified")

    def test_investigations_list_and_detail(self):
        res = self.client.get("/api/v1/investigations")
        self.assertEqual(res.status_code, 200)
        self.assertGreaterEqual(res.json()["total"], 1)
        self.assertIsNone(res.json()["items"][0]["risk_score"])

        detail = self.client.get("/api/v1/investigations/1")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["investigation_code"], "INVG-2026-001")

        missing = self.client.get("/api/v1/investigations/9999")
        self.assertEqual(missing.status_code, 404)

    def test_create_investigation_and_validation(self):
        # Successful save
        res = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP001",
                "invoice_number": "INV-2026-001",
                "overall_risk_level": "High",
                "summary": "Consolidated Coordinator report for INV-2026-001.",
                "recommendation": "Human finance review required",
                "investigation_code": "INVG-TEST-001",
            },
        )
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertEqual(data["investigation_code"], "INVG-TEST-001")
        self.assertEqual(data["status"], "completed")
        self.assertIsNone(data["risk_score"])

        # Duplicate investigation code -> 409
        dup = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP001",
                "invoice_number": "INV-2026-001",
                "overall_risk_level": "High",
                "summary": "Duplicate code test.",
                "investigation_code": "INVG-TEST-001",
            },
        )
        self.assertEqual(dup.status_code, 409)

        # Invalid supplier -> 404
        bad_sup = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP999",
                "overall_risk_level": "Low",
                "summary": "Invalid supplier test.",
            },
        )
        self.assertEqual(bad_sup.status_code, 404)

        # Invalid invoice -> 404
        bad_inv = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP001",
                "invoice_number": "INV-9999",
                "overall_risk_level": "Low",
                "summary": "Invalid invoice test.",
            },
        )
        self.assertEqual(bad_inv.status_code, 404)

        # Mismatched invoice/supplier -> 400 (INV-2026-002 belongs to SUP002)
        mismatch = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP001",
                "invoice_number": "INV-2026-002",
                "overall_risk_level": "Medium",
                "summary": "Mismatch test.",
            },
        )
        self.assertEqual(mismatch.status_code, 400)

    def test_human_review_governance_workflow(self):
        # Create isolated investigation for review tests
        created = self.client.post(
            "/api/v1/investigations",
            json={
                "supplier_code": "SUP001",
                "invoice_number": "INV-2026-001",
                "overall_risk_level": "High",
                "summary": "Governance test report.",
                "investigation_code": "INVG-GOV-001",
            },
        )
        self.assertEqual(created.status_code, 201)
        inv_id = created.json()["id"]

        # Second-person review before finance review -> 400
        early_2nd = self.client.post(
            f"/api/v1/investigations/{inv_id}/second-person-review",
            json={
                "reviewer_name": "Bob",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(early_2nd.status_code, 400)

        # Blank reviewer name -> 422
        blank_name = self.client.post(
            f"/api/v1/investigations/{inv_id}/finance-review",
            json={
                "reviewer_name": "   ",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(blank_name.status_code, 422)

        # Invalid decision -> 422
        bad_decision = self.client.post(
            f"/api/v1/investigations/{inv_id}/finance-review",
            json={
                "reviewer_name": "Alice",
                "review_decision": "approved_payment",
            },
        )
        self.assertEqual(bad_decision.status_code, 422)

        # Nonexistent investigation -> 404
        missing = self.client.post(
            "/api/v1/investigations/99999/finance-review",
            json={
                "reviewer_name": "Alice",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(missing.status_code, 404)

        # Successful finance review -> 200
        fin_ok = self.client.post(
            f"/api/v1/investigations/{inv_id}/finance-review",
            json={
                "reviewer_name": "Alice",
                "review_decision": "reviewed",
                "review_notes": "Checked PO and duplicate flag.",
            },
        )
        self.assertEqual(fin_ok.status_code, 200)
        self.assertEqual(fin_ok.json()["finance_review_status"], "reviewed")
        self.assertEqual(fin_ok.json()["finance_reviewed_by"], "Alice")
        self.assertEqual(fin_ok.json()["status"], "completed")
        self.assertEqual(fin_ok.json()["overall_risk_level"], "High")

        # Repeated finance review -> 409
        fin_dup = self.client.post(
            f"/api/v1/investigations/{inv_id}/finance-review",
            json={
                "reviewer_name": "Charlie",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(fin_dup.status_code, 409)

        # Same reviewer attempting second-person review -> 400
        same_person = self.client.post(
            f"/api/v1/investigations/{inv_id}/second-person-review",
            json={
                "reviewer_name": "alice",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(same_person.status_code, 400)

        # Successful second-person review by different reviewer -> 200
        sec_ok = self.client.post(
            f"/api/v1/investigations/{inv_id}/second-person-review",
            json={
                "reviewer_name": "Bob",
                "review_decision": "requires_follow_up",
                "review_notes": "Awaiting GST certificate.",
            },
        )
        self.assertEqual(sec_ok.status_code, 200)
        self.assertEqual(
            sec_ok.json()["second_person_review_status"], "requires_follow_up"
        )
        self.assertEqual(sec_ok.json()["second_person_reviewed_by"], "Bob")

        # Repeated second-person review -> 409
        sec_dup = self.client.post(
            f"/api/v1/investigations/{inv_id}/second-person-review",
            json={
                "reviewer_name": "Charlie",
                "review_decision": "reviewed",
            },
        )
        self.assertEqual(sec_dup.status_code, 409)


if __name__ == "__main__":
    unittest.main()
