"""Pydantic schemas for Invoice and Duplicate Check endpoints."""

from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class InvoiceResponse(BaseModel):
    """Invoice response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str
    supplier_id: int
    po_number: Optional[str] = None
    item_name: Optional[str] = None
    quantity: Optional[int] = None
    unit_price: Optional[Decimal] = None
    subtotal: Optional[Decimal] = None
    tax_rate: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    amount: Decimal
    currency: str
    invoice_date: Optional[date] = None
    due_date: Optional[date] = None
    status: str
    risk_level: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class InvoiceListResponse(BaseModel):
    """Paginated list of invoices."""

    total: int
    skip: int
    limit: int
    items: List[InvoiceResponse]


class HistoricalInvoiceMatch(BaseModel):
    """Matching historical invoice record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str
    supplier_id: int
    amount: Decimal
    currency: str
    invoice_date: Optional[date] = None
    payment_status: str


class DuplicateCheckResponse(BaseModel):
    """Historical duplicate check response."""

    invoice_id: int
    invoice_number: str
    has_matching_records: bool
    duplicate_assessment_status: str
    matching_records: List[HistoricalInvoiceMatch]
