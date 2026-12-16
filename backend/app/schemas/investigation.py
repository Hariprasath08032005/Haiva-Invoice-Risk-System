"""Pydantic schemas for Risk Investigation endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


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
