"""Risk Investigation ORM model for consolidated Haiva investigation reports."""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class RiskInvestigation(Base):
    """Stores consolidated risk investigation results from Haiva agents."""

    __tablename__ = "risk_investigations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    investigation_code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    invoice_id: Mapped[Optional[int]] = mapped_column(ForeignKey("invoices.id"), nullable=True, index=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False, index=True)
    overall_risk_level: Mapped[str] = mapped_column(String(50), nullable=False)
    risk_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendation: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="completed", nullable=False)
    finance_review_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    finance_reviewed_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    finance_reviewed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    finance_review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    second_person_review_status: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )
    second_person_reviewed_by: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    second_person_reviewed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    second_person_review_notes: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
