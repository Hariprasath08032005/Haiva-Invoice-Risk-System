"""Supplier and supplier-history REST endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.bank_change_history import BankChangeHistory
from app.models.supplier import Supplier
from app.models.supplier_document import SupplierDocument
from app.models.supplier_transaction import SupplierTransaction
from app.schemas.bank_history import BankChangeHistoryListResponse
from app.schemas.document import SupplierDocumentListResponse
from app.schemas.supplier import SupplierListResponse, SupplierResponse
from app.schemas.transaction import SupplierTransactionListResponse

router = APIRouter()


def _get_supplier_or_404(db: Session, supplier_id: int) -> Supplier:
    supplier = db.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplier {supplier_id} not found.",
        )
    return supplier


@router.get(
    "",
    response_model=SupplierListResponse,
    summary="List suppliers",
    description="Retrieve a paginated list of suppliers with masked bank account details.",
)
def list_suppliers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
):
    total = db.execute(select(func.count()).select_from(Supplier)).scalar_one()
    items = db.execute(select(Supplier).offset(skip).limit(limit)).scalars().all()
    return SupplierListResponse(total=total, skip=skip, limit=limit, items=items)


@router.get(
    "/{supplier_id}",
    response_model=SupplierResponse,
    summary="Get supplier details",
    description="Retrieve a single supplier by ID with masked bank account details.",
)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    return _get_supplier_or_404(db, supplier_id)


@router.get(
    "/{supplier_id}/transactions",
    response_model=SupplierTransactionListResponse,
    summary="List supplier transactions",
    description="Retrieve paginated payment and financial transaction history for a supplier.",
)
def list_supplier_transactions(
    supplier_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get_supplier_or_404(db, supplier_id)
    base_query = select(SupplierTransaction).where(SupplierTransaction.supplier_id == supplier_id)
    total = db.execute(select(func.count()).select_from(base_query.subquery())).scalar_one()
    items = db.execute(base_query.offset(skip).limit(limit)).scalars().all()
    return SupplierTransactionListResponse(total=total, skip=skip, limit=limit, items=items)


@router.get(
    "/{supplier_id}/bank-history",
    response_model=BankChangeHistoryListResponse,
    summary="List supplier bank change history",
    description="Retrieve paginated bank account change history for a supplier (last 4 digits only).",
)
def list_supplier_bank_history(
    supplier_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get_supplier_or_404(db, supplier_id)
    base_query = select(BankChangeHistory).where(BankChangeHistory.supplier_id == supplier_id)
    total = db.execute(select(func.count()).select_from(base_query.subquery())).scalar_one()
    items = db.execute(base_query.offset(skip).limit(limit)).scalars().all()
    return BankChangeHistoryListResponse(total=total, skip=skip, limit=limit, items=items)


@router.get(
    "/{supplier_id}/documents",
    response_model=SupplierDocumentListResponse,
    summary="List supplier documents",
    description="Retrieve paginated supporting documents registered for a supplier.",
)
def list_supplier_documents(
    supplier_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    _get_supplier_or_404(db, supplier_id)
    base_query = select(SupplierDocument).where(SupplierDocument.supplier_id == supplier_id)
    total = db.execute(select(func.count()).select_from(base_query.subquery())).scalar_one()
    items = db.execute(base_query.offset(skip).limit(limit)).scalars().all()
    return SupplierDocumentListResponse(total=total, skip=skip, limit=limit, items=items)
