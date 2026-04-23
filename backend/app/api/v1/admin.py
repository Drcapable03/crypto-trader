"""Admin router."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminUserUpdate, AdminTradeUpdate, PayoutSettingsUpdate,
    SystemSettingsResponse, AuditLogResponse, DashboardStats,
)
from app.services.admin_service import AdminService
from app.dependencies import get_current_admin

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Get admin dashboard statistics."""
    stats = await AdminService.get_dashboard_stats(db)
    return stats


@router.get("/users")
async def list_users(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    search: str = None,
    role: str = None,
    is_active: bool = None,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """List all users with pagination and filters."""
    result = await AdminService.list_users(db, page, per_page, search, role, is_active)
    return {
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "full_name": u.full_name,
                "role": u.role,
                "is_active": u.is_active,
                "usdt_balance": u.usdt_balance,
                "created_at": u.created_at,
                "last_login": u.last_login,
            }
            for u in result["users"]
        ],
        "total": result["total"],
        "page": result["page"],
        "per_page": result["per_page"],
    }


@router.post("/users")
async def create_user(
    email: str,
    password: str,
    first_name: str = None,
    last_name: str = None,
    role: str = "user",
    usdt_balance: float = 1000.0,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Create a new user (admin)."""
    try:
        user = await AdminService.create_user(
            db, email, password, first_name, last_name, role, usdt_balance, admin.id
        )
        return {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "usdt_balance": user.usdt_balance,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/users/{user_id}")
async def update_user(
    user_id: UUID,
    data: AdminUserUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Update a user."""
    update_dict = {k: v for k, v in data.model_dump().items() if v is not None}
    try:
        user = await AdminService.update_user(db, user_id, update_dict, admin.id)
        return {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_active": user.is_active,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Delete a user."""
    try:
        await AdminService.delete_user(db, user_id, admin.id)
        return {"message": "User deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/trades")
async def get_all_trades(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    status: str = None,
    user_id: UUID = None,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Get all trades."""
    result = await AdminService.get_trades(db, page, per_page, status, user_id)
    return {
        "trades": [
            {
                "id": t.id,
                "user_id": t.user_id,
                "crypto_symbol": t.crypto_symbol,
                "direction": t.direction,
                "stake": float(t.stake),
                "timeframe_seconds": t.timeframe_seconds,
                "entry_price": float(t.entry_price),
                "exit_price": float(t.exit_price) if t.exit_price else None,
                "status": t.status,
                "profit_loss": float(t.profit_loss) if t.profit_loss else None,
                "started_at": t.started_at,
                "expires_at": t.expires_at,
                "resolved_at": t.resolved_at,
            }
            for t in result["trades"]
        ],
        "total": result["total"],
        "page": result["page"],
        "per_page": result["per_page"],
    }


@router.patch("/trades/{trade_id}")
async def update_trade(
    trade_id: UUID,
    data: AdminTradeUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Manually update a trade."""
    update_dict = {k: v for k, v in data.model_dump().items() if v is not None}
    try:
        trade = await AdminService.update_trade(db, trade_id, update_dict, admin.id)
        return {
            "id": trade.id,
            "status": trade.status,
            "exit_price": float(trade.exit_price) if trade.exit_price else None,
            "profit_loss": float(trade.profit_loss) if trade.profit_loss else None,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/transactions")
async def get_all_transactions(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Get all transactions."""
    from sqlalchemy import select, desc, func
    from app.models.transaction import Transaction

    query = select(Transaction).order_by(desc(Transaction.created_at))

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    transactions = result.scalars().all()

    return {
        "transactions": [
            {
                "id": t.id,
                "user_id": t.user_id,
                "trade_id": t.trade_id,
                "type": t.type,
                "amount": float(t.amount),
                "currency": t.currency,
                "balance_before": float(t.balance_before),
                "balance_after": float(t.balance_after),
                "description": t.description,
                "created_at": t.created_at,
            }
            for t in transactions
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
    }


@router.get("/settings")
async def get_settings(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Get system settings."""
    settings = await AdminService.get_settings(db)
    return settings


@router.patch("/settings")
async def update_settings(
    data: PayoutSettingsUpdate,
    trading_enabled: bool = None,
    maintenance_mode: bool = None,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Update system settings."""
    update_data = data.model_dump()
    if trading_enabled is not None:
        update_data["trading_enabled"] = trading_enabled
    if maintenance_mode is not None:
        update_data["maintenance_mode"] = maintenance_mode

    settings = await AdminService.update_settings(db, update_data, admin.id)
    return settings


@router.get("/audit-logs")
async def get_audit_logs(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Get audit logs."""
    result = await AdminService.get_audit_logs(db, page, per_page)
    return {
        "logs": [
            {
                "id": l.id,
                "admin_id": l.admin_id,
                "action": l.action,
                "entity_type": l.entity_type,
                "entity_id": l.entity_id,
                "details_before": l.details_before,
                "details_after": l.details_after,
                "created_at": l.created_at,
            }
            for l in result["logs"]
        ],
        "total": result["total"],
        "page": result["page"],
        "per_page": result["per_page"],
    }
