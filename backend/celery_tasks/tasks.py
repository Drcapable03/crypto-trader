"""Celery tasks for trade resolution."""

import asyncio
from datetime import datetime, timezone

from celery_tasks.app import celery_app
from app.database import AsyncSessionLocal, sync_engine
from sqlalchemy.orm import Session as SyncSession
from sqlalchemy import select, and_
from app.models.trade import Trade
from app.models.user import User
from app.models.transaction import Transaction
from app.services.price_service import price_service
from app.core.constants import TradeStatus, TransactionType
from decimal import Decimal


@celery_app.task(bind=True, max_retries=3)
def schedule_trade_resolution(self, trade_id: str, delay_seconds: int):
    """Schedule a trade to be resolved after expiry."""
    # This is a countdown - Celery will handle the scheduling
    resolve_trade_at_expiry.apply_async(args=[trade_id], countdown=delay_seconds)
    return {"scheduled": True, "trade_id": trade_id, "delay": delay_seconds}


@celery_app.task(bind=True, max_retries=3)
def resolve_trade_at_expiry(self, trade_id: str):
    """Resolve a single trade at expiry."""
    # Use sync session for Celery
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.config import settings
    from app.models.trade import Trade
    from app.models.user import User
    from app.models.transaction import Transaction
    from app.core.constants import TradeStatus, TransactionType
    from decimal import Decimal
    import httpx
    from app.core.constants import CRYPTO_MAP

    engine = create_engine(settings.SYNC_DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        trade = session.query(Trade).filter(Trade.id == trade_id).first()
        if not trade or trade.status != TradeStatus.PENDING:
            return {"resolved": False, "reason": "Trade not found or already resolved"}

        # Get exit price from CoinGecko (sync)
        cg_id = CRYPTO_MAP.get(trade.crypto_symbol, {}).get("id", trade.crypto_symbol.lower())
        try:
            response = httpx.get(
                f"https://api.coingecko.com/api/v3/simple/price",
                params={"ids": cg_id, "vs_currencies": "usd"},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            exit_price = Decimal(str(data[cg_id]["usd"]))
        except Exception:
            # Cancel trade if price fetch fails
            trade.status = TradeStatus.CANCELLED
            trade.profit_loss = Decimal("0")
            trade.resolved_at = datetime.now(timezone.utc)

            user = session.query(User).filter(User.id == trade.user_id).first()
            if user:
                old_balance = Decimal(str(user.usdt_balance))
                user.usdt_balance = float(old_balance + trade.stake)

                tx = Transaction(
                    user_id=user.id,
                    trade_id=trade.id,
                    type=TransactionType.TRADE_LOSS,
                    amount=0,
                    currency="USDT",
                    balance_before=float(old_balance),
                    balance_after=user.usdt_balance,
                    description=f"Trade cancelled - price unavailable",
                )
                session.add(tx)

            session.commit()
            return {"resolved": True, "trade_id": trade_id, "status": "cancelled"}

        trade.exit_price = exit_price
        trade.resolved_at = datetime.now(timezone.utc)

        # Determine outcome
        price_went_up = exit_price > trade.entry_price

        if trade.direction == "UP" and price_went_up:
            trade.status = TradeStatus.WON
            profit = trade.stake * (trade.payout_rate - Decimal("1"))
            trade.profit_loss = profit
        elif trade.direction == "DOWN" and not price_went_up:
            trade.status = TradeStatus.WON
            profit = trade.stake * (trade.payout_rate - Decimal("1"))
            trade.profit_loss = profit
        else:
            trade.status = TradeStatus.LOST
            trade.profit_loss = -trade.stake

        # Update user balance
        user = session.query(User).filter(User.id == trade.user_id).first()
        if user:
            if trade.status == TradeStatus.WON:
                payout = trade.stake + trade.profit_loss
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
                    description=f"Won {trade.crypto_symbol} {trade.direction} trade",
                )
            else:
                old_balance = Decimal(str(user.usdt_balance))
                tx = Transaction(
                    user_id=user.id,
                    trade_id=trade.id,
                    type=TransactionType.TRADE_LOSS,
                    amount=-float(trade.stake),
                    currency="USDT",
                    balance_before=float(old_balance + trade.stake),
                    balance_after=float(old_balance),
                    description=f"Lost {trade.crypto_symbol} {trade.direction} trade",
                )
            session.add(tx)

        session.commit()
        return {
            "resolved": True,
            "trade_id": trade_id,
            "status": trade.status,
            "exit_price": float(exit_price),
            "profit_loss": float(trade.profit_loss),
        }

    except Exception as exc:
        session.rollback()
        raise self.retry(exc=exc, countdown=60)
    finally:
        session.close()


@celery_app.task
def resolve_expired_trades():
    """Periodic task to resolve all expired pending trades."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.config import settings

    engine = create_engine(settings.SYNC_DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        now = datetime.now(timezone.utc)
        expired_trades = session.query(Trade).filter(
            and_(Trade.status == TradeStatus.PENDING, Trade.expires_at <= now)
        ).all()

        resolved = []
        for trade in expired_trades:
            result = resolve_trade_at_expiry.delay(str(trade.id))
            resolved.append(str(trade.id))

        return {"checked": True, "expired_count": len(expired_trades), "scheduled": resolved}
    finally:
        session.close()
