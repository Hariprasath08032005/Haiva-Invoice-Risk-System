"""Pydantic schemas for Risk Investigation endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class RiskInvestigationCreate(BaseModel):
    """Request schema for persisting a consolidated Coordinator investigation report."""

    supplier_code: str = Field(..., min_length=1, max_length=50)
    invoice_number: Optional[str] = Field(default=None, max_length=100)
    overall_risk_level: str = Field(..., min_length=1, max_length=50)
    summary: str = Field(..., min_length=1)
    recommendation: Optional[str] = Field(default=None, max_length=100)
    risk_score: Optional[float] = None
    investigation_code: Optional[str] = Field(default=None, max_length=100)


class RiskInvestigationResponse(BaseModel):
    """Risk investigation response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    investigation_code: str
    invoice_id: Optional[int] = None
    supplier_id: int
    overall_risk_level: str
    risk_score: Optional[float] = None
    summary: Optional[str] = None
    recommendation: Optional[str] = None
    status: str
    created_at: datetime


class RiskInvestigationListResponse(BaseModel):
    """Paginated list of risk investigations."""

    total: int
    skip: int
    limit: int
    items: List[RiskInvestigationResponse]
