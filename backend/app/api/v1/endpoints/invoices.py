"""Invoice, Purchase Order lookup, and Historical Duplicate Check REST endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.historical_invoice import HistoricalInvoice
from app.models.invoice import Invoice
from app.models.purchase_order import PurchaseOrder
from app.schemas.invoice import (
    DuplicateCheckResponse,
    InvoiceListResponse,
    InvoiceResponse,
)
from app.schemas.purchase_order import PurchaseOrderResponse

router = APIRouter()


def _get_invoice_or_404(db: Session, invoice_id: int) -> Invoice:
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Invoice {invoice_id} not found.",
        )
    return invoice


@router.get(
    "",
    response_model=InvoiceListResponse,
    summary="List invoices",
    description="Retrieve a paginated list of invoices.",
)
def list_invoices(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
):
    total = db.execute(select(func.count()).select_from(Invoice)).scalar_one()
    items = db.execute(select(Invoice).offset(skip).limit(limit)).scalars().all()
    return InvoiceListResponse(total=total, skip=skip, limit=limit, items=items)


@router.get(
    "/{invoice_id}",
    response_model=InvoiceResponse,
    summary="Get invoice details",
    description="Retrieve a single invoice by ID.",
)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    return _get_invoice_or_404(db, invoice_id)


@router.get(
    "/{invoice_id}/purchase-order",
    response_model=PurchaseOrderResponse,
    summary="Get linked purchase order",
    description="Retrieve the purchase order linked to an invoice via po_number.",
)
def get_invoice_purchase_order(invoice_id: int, db: Session = Depends(get_db)):
    invoice = _get_invoice_or_404(db, invoice_id)
    if not invoice.po_number:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Invoice {invoice_id} has no linked purchase order.",
        )
    po = db.execute(
        select(PurchaseOrder).where(PurchaseOrder.po_number == invoice.po_number)
    ).scalar_one_or_none()
    if not po:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Purchase order '{invoice.po_number}' not found.",
        )
    return po


@router.get(
    "/{invoice_id}/duplicate-check",
    response_model=DuplicateCheckResponse,
    summary="Check historical duplicate invoices",
    description=(
        "Compare invoice_number and supplier_id against HistoricalInvoice records. "
        "Distinguishes possible duplicates from confirmed duplicate payments, and returns "
        "'not_verified' when no historical records exist for the supplier."
    ),
)
def check_invoice_duplicates(invoice_id: int, db: Session = Depends(get_db)):
    invoice = _get_invoice_or_404(db, invoice_id)

    supplier_history_count = db.execute(
        select(func.count())
        .select_from(HistoricalInvoice)
        .where(HistoricalInvoice.supplier_id == invoice.supplier_id)
    ).scalar_one()

    if supplier_history_count == 0:
        return DuplicateCheckResponse(
            invoice_id=invoice.id,
            invoice_number=invoice.invoice_number,
            has_matching_records=False,
            duplicate_assessment_status="not_verified",
            matching_records=[],
        )

    matches = (
        db.execute(
            select(HistoricalInvoice).where(
                HistoricalInvoice.supplier_id == invoice.supplier_id,
                HistoricalInvoice.invoice_number == invoice.invoice_number,
            )
        )
        .scalars()
        .all()
    )

    if not matches:
        assessment = "no_matching_historical_invoice"
    elif any(m.payment_status.lower() == "paid" for m in matches):
        assessment = "possible_duplicate_with_paid_history"
    else:
        assessment = "possible_duplicate"

    return DuplicateCheckResponse(
        invoice_id=invoice.id,
        invoice_number=invoice.invoice_number,
        has_matching_records=len(matches) > 0,
        duplicate_assessment_status=assessment,
        matching_records=matches,
    )
