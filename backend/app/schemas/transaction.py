"""Transaction schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class TransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(deposit|withdrawal|admin_adjustment)$")
    amount: float = Field(..., gt=0)
    currency: str = "USDT"
    description: Optional[str] = None


class TransactionResponse(BaseModel):
    id: UUID
    user_id: UUID
    trade_id: Optional[UUID] = None
    type: str
    amount: float
    currency: str
    balance_before: float
    balance_after: float
    description: Optional[str] = None
    reference_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TransactionList(BaseModel):
    transactions: list[TransactionResponse]
    total: int
    page: int
    per_page: int


class FundAccountRequest(BaseModel):
    user_id: UUID
    amount: float = Field(..., gt=0)
    currency: str = "USDT"
    description: Optional[str] = "Admin funding"
