"""Bank Change History ORM model aligned with BankChangeHistory."""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class BankChangeHistory(Base):
    """Tracks supplier bank account changes using masked last-4 digits only."""

    __tablename__ = "bank_change_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False, index=True)
    previous_account_last4: Mapped[Optional[str]] = mapped_column(String(4), nullable=True)
    new_account_last4: Mapped[str] = mapped_column(String(4), nullable=False)
    previous_ifsc: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    new_ifsc: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    bank_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    change_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verified: Mapped[str] = mapped_column(String(50), default="unverified", nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
