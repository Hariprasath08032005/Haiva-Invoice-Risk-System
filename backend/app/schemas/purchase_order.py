"""Pydantic schemas for Purchase Order endpoints."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PurchaseOrderResponse(BaseModel):
    """Purchase order response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    po_number: str
    supplier_id: int
    item_name: Optional[str] = None
    quantity: Optional[int] = None
    unit_price: Optional[Decimal] = None
    subtotal: Optional[Decimal] = None
    tax_rate: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Decimal
    currency: str
    order_date: Optional[date] = None
    status: str
    created_at: datetime
