"""Wallet/Balance management service."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.models.user import User
from app.models.transaction import Transaction
from app.core.constants import TransactionType


BALANCE_FIELDS = {
    "USDT": "usdt_balance",
    "BTC": "btc_balance",
    "ETH": "eth_balance",
    "SOL": "sol_balance",
    "XRP": "xrp_balance",
    "BNB": "bnb_balance",
    "DOGE": "doge_balance",
    "ADA": "ada_balance",
    "AVAX": "avax_balance",
    "TRX": "trx_balance",
    "TON": "ton_balance",
    "LINK": "link_balance",
    "SHIB": "shib_balance",
}


class WalletService:
    """Handles balance operations and transaction ledger."""

    @staticmethod
    def get_balance_field(currency: str) -> str:
        field = BALANCE_FIELDS.get(currency.upper())
        if not field:
            raise ValueError(f"Unsupported currency: {currency}")
        return field

    @classmethod
    async def get_balance(cls, user: User, currency: str = "USDT") -> float:
        field = cls.get_balance_field(currency)
        return getattr(user, field, 0.0)

    @classmethod
    async def deposit(
        cls,
        db: AsyncSession,
        user: User,
        amount: float,
        currency: str = "USDT",
        description: str = "Deposit",
        reference_id: Optional[str] = None,
    ) -> dict:
        if amount <= 0:
            raise ValueError("Amount must be positive")

        field = cls.get_balance_field(currency)
        old_balance = Decimal(str(getattr(user, field)))
        new_balance = old_balance + Decimal(str(amount))
        setattr(user, field, float(new_balance))

        tx = Transaction(
            user_id=user.id,
            type=TransactionType.DEPOSIT,
            amount=amount,
            currency=currency.upper(),
            balance_before=float(old_balance),
            balance_after=float(new_balance),
            description=description,
            reference_id=reference_id,
        )
        db.add(tx)
        await db.commit()

        return {
            "amount": amount,
            "currency": currency.upper(),
            "balance_before": float(old_balance),
            "balance_after": float(new_balance),
        }

    @classmethod
    async def withdraw(
        cls,
        db: AsyncSession,
        user: User,
        amount: float,
        currency: str = "USDT",
        description: str = "Withdrawal",
    ) -> dict:
        if amount <= 0:
            raise ValueError("Amount must be positive")

        field = cls.get_balance_field(currency)
        current = Decimal(str(getattr(user, field)))

        if current < Decimal(str(amount)):
            raise ValueError("Insufficient balance")

        new_balance = current - Decimal(str(amount))
        setattr(user, field, float(new_balance))

        tx = Transaction(
            user_id=user.id,
            type=TransactionType.WITHDRAWAL,
            amount=-amount,
            currency=currency.upper(),
            balance_before=float(current),
            balance_after=float(new_balance),
            description=description,
        )
        db.add(tx)
        await db.commit()

        return {
            "amount": amount,
            "currency": currency.upper(),
            "balance_before": float(current),
            "balance_after": float(new_balance),
        }

    @classmethod
    async def admin_adjust_balance(
        cls,
        db: AsyncSession,
        user: User,
        amount: float,
        currency: str = "USDT",
        description: str = "Admin adjustment",
        admin_id: Optional[UUID] = None,
    ) -> dict:
        """Admin-adjust balance (can be positive or negative)."""
        field = cls.get_balance_field(currency)
        old_balance = Decimal(str(getattr(user, field)))
        new_balance = old_balance + Decimal(str(amount))

        if new_balance < 0:
            new_balance = Decimal("0")

        setattr(user, field, float(new_balance))

        tx = Transaction(
            user_id=user.id,
            type=TransactionType.ADMIN_ADJUSTMENT,
            amount=amount,
            currency=currency.upper(),
            balance_before=float(old_balance),
            balance_after=float(new_balance),
            description=description,
            metadata_json=f"{{\"admin_id\": \"{str(admin_id)}\"}}" if admin_id else None,
        )
        db.add(tx)
        await db.commit()

        return {
            "amount": amount,
            "currency": currency.upper(),
            "balance_before": float(old_balance),
            "balance_after": float(new_balance),
        }

    @staticmethod
    async def get_transactions(
        db: AsyncSession,
        user_id: UUID,
        page: int = 1,
        per_page: int = 20,
        tx_type: Optional[str] = None,
    ) -> dict:
        query = select(Transaction).where(Transaction.user_id == user_id)

        if tx_type:
            query = query.where(Transaction.type == tx_type)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        query = query.order_by(desc(Transaction.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)

        result = await db.execute(query)
        transactions = result.scalars().all()

        return {
            "transactions": list(transactions),
            "total": total,
            "page": page,
            "per_page": per_page,
        }
