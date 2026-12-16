"""Risk Investigation REST endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.risk_investigation import RiskInvestigation
from app.schemas.investigation import (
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
