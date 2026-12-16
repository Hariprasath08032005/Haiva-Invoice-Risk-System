"""Pydantic schemas for Supplier Document endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class SupplierDocumentResponse(BaseModel):
    """Supplier document response schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    supplier_id: int
    document_name: str
    document_type: str
    external_file_id: Optional[str] = None
    verification_status: str
    uploaded_at: datetime


class SupplierDocumentListResponse(BaseModel):
    """Paginated list of supplier documents."""

    total: int
    skip: int
    limit: int
    items: List[SupplierDocumentResponse]
