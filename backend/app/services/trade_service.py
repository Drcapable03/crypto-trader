"""Trade execution and resolution service."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, and_

from app.models.trade import Trade
from app.models.transaction import Transaction
from app.models.user import User
from app.models.system_setting import SystemSetting
from app.schemas.trade import TradeCreate, TradeFilter
from app.core.constants import (
    CRYPTO_MAP, TRADING_TIMEFRAMES, TradeStatus, TransactionType, DEFAULT_PAYOUT_RATES
)
from app.services.price_service import price_service


async def get_payout_rate(db: AsyncSession, timeframe: int) -> Decimal:
    """Get payout rate for a timeframe from settings or defaults."""
    result = await db.execute(
        select(SystemSetting).where(SystemSetting.key == f"payout_{timeframe}s")
    )
    setting = result.scalar_one_or_none()
    if setting:
        return Decimal(setting.value)
    return Decimal(str(DEFAULT_PAYOUT_RATES.get(timeframe, 1.78)))


async def is_trading_enabled(db: AsyncSession) -> bool:
    """Check if trading is globally enabled."""
    result = await db.execute(
        select(SystemSetting).where(SystemSetting.key == "trading_enabled")
    )
    setting = result.scalar_one_or_none()
    if setting:
        return setting.value.lower() == "true"
    return True


class TradeService:
    """Handles trade placement and resolution."""

    @staticmethod
    async def create_trade(
        db: AsyncSession,
        user: User,
        trade_data: TradeCreate,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Trade:
        # Check if trading is enabled
        if not await is_trading_enabled(db):
            raise ValueError("Trading is currently paused")

        # Validate balance
        stake = Decimal(str(trade_data.stake))
        if user.usdt_balance < float(stake):
            raise ValueError("Insufficient USDT balance")

        # Get current price
        entry_price = Decimal(str(await price_service.get_price(trade_data.crypto_symbol)))

        # Get payout rate
        payout_rate = await get_payout_rate(db, trade_data.timeframe_seconds)

        # Calculate expiry
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=trade_data.timeframe_seconds)

        # Create trade
        trade = Trade(
            user_id=user.id,
            crypto_symbol=trade_data.crypto_symbol,
            direction=trade_data.direction.upper(),
            stake=stake,
            timeframe_seconds=trade_data.timeframe_seconds,
            payout_rate=payout_rate,
            entry_price=entry_price,
            expires_at=expires_at,
            status=TradeStatus.PENDING,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        db.add(trade)

        # Deduct balance
        old_balance = Decimal(str(user.usdt_balance))
        user.usdt_balance = float(old_balance - stake)
        new_balance = Decimal(str(user.usdt_balance))

        # Create transaction record
        transaction = Transaction(
            user_id=user.id,
            trade_id=trade.id,
            type=TransactionType.TRADE_STAKE,
            amount=-float(stake),
            currency="USDT",
            balance_before=float(old_balance),
            balance_after=float(new_balance),
            description=f"Stake for {trade_data.crypto_symbol} {trade_data.direction} trade",
        )
        db.add(transaction)

        await db.commit()
        await db.refresh(trade)
        return trade

    @staticmethod
    async def resolve_trade(db: AsyncSession, trade_id: UUID) -> Trade:
        """Resolve a trade at expiry. Called by Celery."""
        result = await db.execute(select(Trade).where(Trade.id == trade_id))
        trade = result.scalar_one_or_none()

        if not trade or trade.status != TradeStatus.PENDING:
            return trade

        # Get current price
        try:
            exit_price = Decimal(str(await price_service.get_price(trade.crypto_symbol)))
        except Exception:
            # If price fetch fails, cancel the trade and refund
            trade.status = TradeStatus.CANCELLED
            trade.profit_loss = Decimal("0")
            trade.resolved_at = datetime.now(timezone.utc)

            # Refund stake
            user_result = await db.execute(select(User).where(User.id == trade.user_id))
            user = user_result.scalar_one()
            user.usdt_balance = float(Decimal(str(user.usdt_balance)) + trade.stake)

            refund_tx = Transaction(
                user_id=user.id,
                trade_id=trade.id,
                type=TransactionType.TRADE_LOSS,
                amount=0,
                currency="USDT",
                balance_before=float(Decimal(str(user.usdt_balance)) - trade.stake),
                balance_after=user.usdt_balance,
                description=f"Trade cancelled - price fetch failed",
            )
            db.add(refund_tx)
            await db.commit()
            return trade

        trade.exit_price = exit_price
        trade.resolved_at = datetime.now(timezone.utc)

        # Determine outcome
        entry_price = trade.entry_price
        direction = trade.direction

        price_went_up = exit_price > entry_price

        if direction == "UP" and price_went_up:
            trade.status = TradeStatus.WON
            profit = trade.stake * (trade.payout_rate - Decimal("1"))
            trade.profit_loss = profit
        elif direction == "DOWN" and not price_went_up:
            trade.status = TradeStatus.WON
            profit = trade.stake * (trade.payout_rate - Decimal("1"))
            trade.profit_loss = profit
        else:
            trade.status = TradeStatus.LOST
            trade.profit_loss = -trade.stake

        # Update user balance
        user_result = await db.execute(select(User).where(User.id == trade.user_id))
        user = user_result.scalar_one()

        if trade.status == TradeStatus.WON:
            payout = trade.stake + trade.profit_loss  # stake + profit
            old_balance = Decimal(str(user.usdt_balance))
            user.usdt_balance = float(Decimal(str(user.usdt_balance)) + payout)

            tx = Transaction(
                user_id=user.id,
                trade_id=trade.id,
                type=TransactionType.TRADE_WIN,
                amount=float(payout),
                currency="USDT",
                balance_before=float(old_balance),
                balance_after=user.usdt_balance,
                description=f"Won {trade.crypto_symbol} {trade.direction} trade - Payout: {float(payout):.2f} USDT",
            )
        else:
            old_balance = Decimal(str(user.usdt_balance))
            # Loss already deducted at stake time
            tx = Transaction(
                user_id=user.id,
                trade_id=trade.id,
                type=TransactionType.TRADE_LOSS,
                amount=-float(trade.stake),
                currency="USDT",
                balance_before=float(old_balance + trade.stake),
                balance_after=float(old_balance),
                description=f"Lost {trade.crypto_symbol} {trade.direction} trade - Stake: {float(trade.stake):.2f} USDT",
            )

        db.add(tx)
        await db.commit()
        await db.refresh(trade)
        return trade

    @staticmethod
    async def get_user_trades(
        db: AsyncSession,
        user_id: UUID,
        filters: Optional[TradeFilter] = None,
    ) -> dict:
        query = select(Trade).where(Trade.user_id == user_id)

        if filters:
            if filters.status:
                query = query.where(Trade.status == filters.status)
            if filters.crypto_symbol:
                query = query.where(Trade.crypto_symbol == filters.crypto_symbol.upper())
            if filters.direction:
                query = query.where(Trade.direction == filters.direction.upper())
            if filters.from_date:
                query = query.where(Trade.created_at >= filters.from_date)
            if filters.to_date:
                query = query.where(Trade.created_at <= filters.to_date)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # Order by created_at desc
        query = query.order_by(desc(Trade.created_at))

        page = filters.page if filters else 1
        per_page = filters.per_page if filters else 20

        query = query.offset((page - 1) * per_page).limit(per_page)

        result = await db.execute(query)
        trades = result.scalars().all()

        return {
            "trades": list(trades),
            "total": total,
            "page": page,
            "per_page": per_page,
        }

    @staticmethod
    async def get_pending_trades(db: AsyncSession) -> list[Trade]:
        """Get all pending trades that have expired (for resolution)."""
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Trade)
            .where(and_(Trade.status == TradeStatus.PENDING, Trade.expires_at <= now))
        )
        return list(result.scalars().all())
