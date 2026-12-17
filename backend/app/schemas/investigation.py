"""Pydantic schemas for Risk Investigation endpoints."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    finance_review_status: Optional[str] = None
    finance_reviewed_by: Optional[str] = None
    finance_reviewed_at: Optional[datetime] = None
    finance_review_notes: Optional[str] = None
    second_person_review_status: Optional[str] = None
    second_person_reviewed_by: Optional[str] = None
    second_person_reviewed_at: Optional[datetime] = None
    second_person_review_notes: Optional[str] = None
    created_at: datetime


class ReviewActionRequest(BaseModel):
    """Request schema for recording a human finance or second-person review."""

    reviewer_name: str = Field(..., min_length=1, max_length=255)
    review_decision: Literal["reviewed", "requires_follow_up"]
    review_notes: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("reviewer_name")
    @classmethod
    def reviewer_name_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("reviewer_name must not be blank.")
        return stripped


class RiskInvestigationListResponse(BaseModel):
    """Paginated list of risk investigations."""

    total: int
    skip: int
    limit: int
    items: List[RiskInvestigationResponse]
