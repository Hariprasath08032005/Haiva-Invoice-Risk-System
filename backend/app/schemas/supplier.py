"""Pydantic schemas for Supplier endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, computed_field


def mask_last4(last4: Optional[str]) -> Optional[str]:
    """Return a masked bank account string showing only the last 4 digits."""
    if not last4:
        return None
    return f"****{last4[-4:]}"


class SupplierResponse(BaseModel):
    """Supplier response schema with masked bank account."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    supplier_code: str
    name: str
    tax_id: Optional[str] = None
    email: Optional[str] = None
    ifsc: Optional[str] = None
    country: Optional[str] = None
    status: str
    risk_score: Optional[float] = None
    bank_name: Optional[str] = None
    bank_account_last4: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def masked_bank_account(self) -> Optional[str]:
        return mask_last4(self.bank_account_last4)


class SupplierListResponse(BaseModel):
    """Paginated list of suppliers."""

    total: int
    skip: int
    limit: int
    items: List[SupplierResponse]
