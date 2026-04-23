"""Admin operations service."""

import json
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_

from app.models.user import User
from app.models.trade import Trade
from app.models.transaction import Transaction
from app.models.audit_log import AuditLog
from app.models.system_setting import SystemSetting
from app.security import get_password_hash
from app.core.constants import (
    CRYPTO_MAP, DEFAULT_PAYOUT_RATES, TradeStatus, UserRole, TransactionType
)


class AdminService:
    """Admin CRUD and system management."""

    @staticmethod
    async def create_user(
        db: AsyncSession,
        email: str,
        password: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        role: str = UserRole.USER,
        usdt_balance: float = 1000.0,
        admin_id: Optional[UUID] = None,
    ) -> User:
        # Check if user exists
        result = await db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            raise ValueError("User with this email already exists")

        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            first_name=first_name,
            last_name=last_name,
            role=role,
            usdt_balance=usdt_balance,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        # Log action
        await AdminService.log_action(
            db, admin_id, "create_user", "user", str(user.id),
            details_after=json.dumps({"email": email, "role": role, "balance": usdt_balance}),
        )

        return user

    @staticmethod
    async def update_user(
        db: AsyncSession,
        user_id: UUID,
        data: dict,
        admin_id: Optional[UUID] = None,
    ) -> User:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")

        before = json.dumps({
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_active": user.is_active,
        })

        allowed_fields = ["first_name", "last_name", "role", "is_active", "avatar_url"]
        for field, value in data.items():
            if field in allowed_fields and value is not None:
                setattr(user, field, value)

        await db.commit()
        await db.refresh(user)

        after = json.dumps({
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_active": user.is_active,
        })

        await AdminService.log_action(
            db, admin_id, "update_user", "user", str(user_id),
            details_before=before, details_after=after,
        )

        return user

    @staticmethod
    async def delete_user(db: AsyncSession, user_id: UUID, admin_id: Optional[UUID] = None) -> bool:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")

        await AdminService.log_action(
            db, admin_id, "delete_user", "user", str(user_id),
            details_before=json.dumps({"email": user.email, "role": user.role}),
        )

        await db.delete(user)
        await db.commit()
        return True

    @staticmethod
    async def list_users(
        db: AsyncSession,
        page: int = 1,
        per_page: int = 20,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> dict:
        query = select(User)

        if search:
            query = query.where(
                User.email.ilike(f"%{search}%") |
                User.first_name.ilike(f"%{search}%") |
                User.last_name.ilike(f"%{search}%")
            )
        if role:
            query = query.where(User.role == role)
        if is_active is not None:
            query = query.where(User.is_active == is_active)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        query = query.order_by(desc(User.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)

        result = await db.execute(query)
        users = result.scalars().all()

        return {"users": list(users), "total": total, "page": page, "per_page": per_page}

    @staticmethod
    async def get_trades(
        db: AsyncSession,
        page: int = 1,
        per_page: int = 20,
        status: Optional[str] = None,
        user_id: Optional[UUID] = None,
    ) -> dict:
        query = select(Trade)

        if status:
            query = query.where(Trade.status == status)
        if user_id:
            query = query.where(Trade.user_id == user_id)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        query = query.order_by(desc(Trade.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)

        result = await db.execute(query)
        trades = result.scalars().all()

        return {"trades": list(trades), "total": total, "page": page, "per_page": per_page}

    @staticmethod
    async def update_trade(
        db: AsyncSession,
        trade_id: UUID,
        data: dict,
        admin_id: Optional[UUID] = None,
    ) -> Trade:
        result = await db.execute(select(Trade).where(Trade.id == trade_id))
        trade = result.scalar_one_or_none()
        if not trade:
            raise ValueError("Trade not found")

        before = json.dumps({
            "status": trade.status,
            "exit_price": str(trade.exit_price) if trade.exit_price else None,
            "profit_loss": str(trade.profit_loss) if trade.profit_loss else None,
        })

        allowed = ["status", "exit_price", "profit_loss"]
        for field, value in data.items():
            if field in allowed and value is not None:
                setattr(trade, field, value)

        if "status" in data and data["status"] in [TradeStatus.WON, TradeStatus.LOST]:
            trade.resolved_at = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(trade)

        after = json.dumps({
            "status": trade.status,
            "exit_price": str(trade.exit_price) if trade.exit_price else None,
            "profit_loss": str(trade.profit_loss) if trade.profit_loss else None,
        })

        await AdminService.log_action(
            db, admin_id, "update_trade", "trade", str(trade_id),
            details_before=before, details_after=after,
        )

        return trade

    @staticmethod
    async def get_settings(db: AsyncSession) -> dict:
        result = await db.execute(select(SystemSetting))
        settings = result.scalars().all()

        # Build response with defaults
        response = {
            "payout_60": DEFAULT_PAYOUT_RATES[60],
            "payout_300": DEFAULT_PAYOUT_RATES[300],
            "payout_900": DEFAULT_PAYOUT_RATES[900],
            "payout_1800": DEFAULT_PAYOUT_RATES[1800],
            "trading_enabled": "true",
            "maintenance_mode": "false",
        }

        for s in settings:
            key = s.key
            if s.value_type == "float":
                response[key] = float(s.value)
            elif s.value_type == "bool":
                response[key] = s.value.lower() == "true"
            else:
                response[key] = s.value

        return response

    @staticmethod
    async def update_settings(
        db: AsyncSession,
        data: dict,
        admin_id: Optional[UUID] = None,
    ) -> dict:
        payout_map = {
            "payout_1m": (60, "float"),
            "payout_5m": (300, "float"),
            "payout_15m": (900, "float"),
            "payout_30m": (1800, "float"),
        }

        before = {}
        after = {}

        for key, (tf, vtype) in payout_map.items():
            if key in data:
                setting_key = f"payout_{tf}s"
                # Get existing
                result = await db.execute(
                    select(SystemSetting).where(SystemSetting.key == setting_key)
                )
                existing = result.scalar_one_or_none()

                if existing:
                    before[setting_key] = existing.value
                    existing.value = str(data[key])
                    existing.value_type = vtype
                    after[setting_key] = existing.value
                else:
                    new_setting = SystemSetting(
                        key=setting_key,
                        value=str(data[key]),
                        value_type=vtype,
                        description=f"Payout rate for {tf}s timeframe",
                    )
                    db.add(new_setting)
                    after[setting_key] = str(data[key])

        # Handle boolean settings
        for key in ["trading_enabled", "maintenance_mode"]:
            if key in data:
                result = await db.execute(
                    select(SystemSetting).where(SystemSetting.key == key)
                )
                existing = result.scalar_one_or_none()
                value = "true" if data[key] else "false"

                if existing:
                    before[key] = existing.value
                    existing.value = value
                    existing.value_type = "bool"
                    after[key] = value
                else:
                    new_setting = SystemSetting(
                        key=key,
                        value=value,
                        value_type="bool",
                        description=key.replace("_", " ").title(),
                    )
                    db.add(new_setting)
                    after[key] = value

        await db.commit()

        await AdminService.log_action(
            db, admin_id, "update_settings", "setting", "global",
            details_before=json.dumps(before) if before else None,
            details_after=json.dumps(after) if after else None,
        )

        return await AdminService.get_settings(db)

    @staticmethod
    async def log_action(
        db: AsyncSession,
        admin_id: Optional[UUID],
        action: str,
        entity_type: str,
        entity_id: str,
        details_before: Optional[str] = None,
        details_after: Optional[str] = None,
    ) -> AuditLog:
        log = AuditLog(
            admin_id=admin_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details_before=details_before,
            details_after=details_after,
        )
        db.add(log)
        await db.commit()
        return log

    @staticmethod
    async def get_audit_logs(
        db: AsyncSession,
        page: int = 1,
        per_page: int = 50,
    ) -> dict:
        query = select(AuditLog).order_by(desc(AuditLog.created_at))

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        query = query.offset((page - 1) * per_page).limit(per_page)
        result = await db.execute(query)
        logs = result.scalars().all()

        return {"logs": list(logs), "total": total, "page": page, "per_page": per_page}

    @staticmethod
    async def get_dashboard_stats(db: AsyncSession) -> dict:
        from datetime import timedelta

        now = datetime.now(timezone.utc)
        day_ago = now - timedelta(days=1)

        # Total users
        result = await db.execute(select(func.count()).select_from(User))
        total_users = result.scalar()

        # Active today
        result = await db.execute(
            select(func.count()).select_from(User).where(User.last_login >= day_ago)
        )
        active_today = result.scalar()

        # Total trades 24h
        result = await db.execute(
            select(func.count()).select_from(Trade).where(Trade.created_at >= day_ago)
        )
        trades_24h = result.scalar()

        # Volume 24h
        result = await db.execute(
            select(func.sum(Trade.stake)).select_from(Trade).where(Trade.created_at >= day_ago)
        )
        volume_24h = result.scalar() or 0

        # Pending trades
        result = await db.execute(
            select(func.count()).select_from(Trade).where(Trade.status == TradeStatus.PENDING)
        )
        pending_trades = result.scalar()

        return {
            "total_users": total_users,
            "active_users_today": active_today,
            "total_trades_24h": trades_24h,
            "total_volume_24h": float(volume_24h),
            "pending_trades": pending_trades,
        }
