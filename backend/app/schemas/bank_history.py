"""Pydantic schemas for Bank Change History endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, computed_field

from app.schemas.supplier import mask_last4


class BankChangeHistoryResponse(BaseModel):
    """Bank change history response schema with masked account numbers."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    supplier_id: int
    previous_account_last4: Optional[str] = None
    new_account_last4: str
    previous_ifsc: Optional[str] = None
    new_ifsc: Optional[str] = None
    bank_name: Optional[str] = None
    change_reason: Optional[str] = None
    verified: str
    changed_at: datetime

    @computed_field
    @property
    def masked_previous_account(self) -> Optional[str]:
        return mask_last4(self.previous_account_last4)

    @computed_field
    @property
    def masked_new_account(self) -> Optional[str]:
        return mask_last4(self.new_account_last4)


class BankChangeHistoryListResponse(BaseModel):
    """Paginated list of bank change history records."""

    total: int
    skip: int
    limit: int
    items: List[BankChangeHistoryResponse]
