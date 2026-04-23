"""Admin schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.user import UserResponse


class AdminUserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[str] = Field(default=None, pattern="^(user|admin)$")
    is_active: Optional[bool] = None


class AdminTradeUpdate(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(pending|won|lost|cancelled)$")
    exit_price: Optional[float] = None
    profit_loss: Optional[float] = None
    resolved_at: Optional[datetime] = None


class PayoutSettingsUpdate(BaseModel):
    payout_1m: float = Field(..., ge=1.0, le=5.0)
    payout_5m: float = Field(..., ge=1.0, le=5.0)
    payout_15m: float = Field(..., ge=1.0, le=5.0)
    payout_30m: float = Field(..., ge=1.0, le=5.0)


class SystemSettingsResponse(BaseModel):
    payout_1m: float
    payout_5m: float
    payout_15m: float
    payout_30m: float
    trading_enabled: bool
    maintenance_mode: bool


class AuditLogResponse(BaseModel):
    id: UUID
    admin_id: Optional[UUID] = None
    target_user_id: Optional[UUID] = None
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    details_before: Optional[str] = None
    details_after: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_users: int
    active_users_today: int
    total_trades_24h: int
    total_volume_24h: float
    pending_trades: int
    recent_trades: list[dict]
    recent_users: list[dict]
