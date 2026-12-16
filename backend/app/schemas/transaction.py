"""Pydantic schemas for Supplier Transaction endpoints."""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class SupplierTransactionResponse(BaseModel):
    """Supplier transaction response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    transaction_ref: str
    supplier_id: int
    invoice_number: Optional[str] = None
    amount: Decimal
    currency: str
    transaction_type: str
    status: Optional[str] = None
    transaction_date: Optional[datetime] = None
    created_at: datetime


class SupplierTransactionListResponse(BaseModel):
    """Paginated list of supplier transactions."""

    total: int
    skip: int
    limit: int
    items: List[SupplierTransactionResponse]
