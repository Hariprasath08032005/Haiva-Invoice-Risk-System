"""Risk Investigation REST endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.invoice import Invoice
from app.models.risk_investigation import RiskInvestigation
from app.models.supplier import Supplier
from app.schemas.investigation import (
    RiskInvestigationCreate,
    RiskInvestigationListResponse,
    RiskInvestigationResponse,
)

router = APIRouter()


@router.get(
    "",
    response_model=RiskInvestigationListResponse,
    summary="List risk investigations",
    description="Retrieve a paginated list of existing RiskInvestigation records.",
)
def list_investigations(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
):
    total = db.execute(select(func.count()).select_from(RiskInvestigation)).scalar_one()
    items = db.execute(select(RiskInvestigation).offset(skip).limit(limit)).scalars().all()
    return RiskInvestigationListResponse(total=total, skip=skip, limit=limit, items=items)


@router.get(
    "/{investigation_id}",
    response_model=RiskInvestigationResponse,
    summary="Get risk investigation details",
    description="Retrieve a single RiskInvestigation record by ID.",
)
def get_investigation(investigation_id: int, db: Session = Depends(get_db)):
    investigation = db.get(RiskInvestigation, investigation_id)
    if not investigation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Risk investigation {investigation_id} not found.",
        )
    return investigation


@router.post(
    "",
    response_model=RiskInvestigationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Save consolidated risk investigation report",
    description="Persist a consolidated Haiva Coordinator risk investigation report to PostgreSQL.",
)
def create_investigation(
    payload: RiskInvestigationCreate,
    db: Session = Depends(get_db),
):
    supplier = db.execute(
        select(Supplier).where(Supplier.supplier_code == payload.supplier_code)
    ).scalar_one_or_none()
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Supplier '{payload.supplier_code}' not found.",
        )

    invoice_id = None
    if payload.invoice_number:
        invoice = db.execute(
            select(Invoice).where(Invoice.invoice_number == payload.invoice_number)
        ).scalar_one_or_none()
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Invoice '{payload.invoice_number}' not found.",
            )
        if invoice.supplier_id != supplier.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Invoice '{payload.invoice_number}' does not belong to "
                    f"supplier '{payload.supplier_code}'."
                ),
            )
        invoice_id = invoice.id

    code = payload.investigation_code or f"INVG-{uuid.uuid4().hex[:10].upper()}"
    existing = db.execute(
        select(RiskInvestigation).where(RiskInvestigation.investigation_code == code)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Investigation code '{code}' already exists.",
        )

    record = RiskInvestigation(
        investigation_code=code,
        invoice_id=invoice_id,
        supplier_id=supplier.id,
        overall_risk_level=payload.overall_risk_level,
        risk_score=payload.risk_score,
        summary=payload.summary,
        recommendation=payload.recommendation,
        status="completed",
    )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save risk investigation.",
        ) from exc
