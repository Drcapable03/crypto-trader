"""Price/ market data schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class PriceTick(BaseModel):
    symbol: str
    coingecko_id: str
    name: str
    price_usd: float
    change_24h: Optional[float] = None
    volume_24h: Optional[float] = None
    market_cap: Optional[float] = None
    last_updated: datetime


class PriceHistoryRequest(BaseModel):
    symbol: str
    vs_currency: str = "usd"
    days: int = 1


class CandleData(BaseModel):
    timestamp: int
    open: float
    high: float
    low: float
    close: float


class PriceHistoryResponse(BaseModel):
    symbol: str
    prices: list[list[float]]  # [timestamp, price]
    market_caps: Optional[list[list[float]]] = None
    total_volumes: Optional[list[list[float]]] = None


class TickerResponse(BaseModel):
    prices: dict[str, float]  # symbol -> price
    updated_at: datetime
