"""Trade schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.core.constants import CRYPTO_MAP, TRADING_TIMEFRAMES


class TradeCreate(BaseModel):
    crypto_symbol: str
    direction: str = Field(..., pattern="^(UP|DOWN)$")
    stake: float = Field(..., ge=1.0, le=10000.0)
    timeframe_seconds: int = Field(...)

    @field_validator("crypto_symbol")
    @classmethod
    def validate_crypto(cls, v):
        if v.upper() not in CRYPTO_MAP:
            raise ValueError(f"Unsupported cryptocurrency: {v}")
        return v.upper()

    @field_validator("timeframe_seconds")
    @classmethod
    def validate_timeframe(cls, v):
        if v not in TRADING_TIMEFRAMES:
            raise ValueError(f"Invalid timeframe. Choose from: {list(TRADING_TIMEFRAMES.keys())}")
        return v


class TradeResponse(BaseModel):
    id: UUID
    crypto_symbol: str
    direction: str
    stake: float
    timeframe_seconds: int
    payout_rate: float
    entry_price: float
    exit_price: Optional[float] = None
    started_at: datetime
    expires_at: datetime
    resolved_at: Optional[datetime] = None
    status: str
    profit_loss: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TradeList(BaseModel):
    trades: list[TradeResponse]
    total: int
    page: int
    per_page: int


class TradeFilter(BaseModel):
    status: Optional[str] = None
    crypto_symbol: Optional[str] = None
    direction: Optional[str] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=100)
