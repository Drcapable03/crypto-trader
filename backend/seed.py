#!/usr/bin/env python3
"""Seed script: create admin user, demo users, sample trades."""

import asyncio
import random
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models.user import User
from app.models.trade import Trade
from app.models.transaction import Transaction
from app.security import get_password_hash
from app.core.constants import TradeStatus, TransactionType


async def seed():
    async with AsyncSessionLocal() as db:
        # Check if admin exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.email == "admin@cryptex.local"))
        if result.scalar_one_or_none():
            print("Database already seeded.")
            return

        print("Seeding database...")

        # Create admin
        admin = User(
            email="admin@cryptex.local",
            hashed_password=get_password_hash("admin123"),
            first_name="System",
            last_name="Administrator",
            role="admin",
            usdt_balance=100000.0,
            is_active=True,
            is_verified=True,
        )
        db.add(admin)

        # Create demo users
        demo_users = []
        demo_data = [
            ("alice@demo.com", "Alice", "Trader", 5000.0),
            ("bob@demo.com", "Bob", "Investor", 2500.0),
            ("charlie@demo.com", "Charlie", "Speculator", 1000.0),
            ("diana@demo.com", "Diana", "Analyst", 7500.0),
            ("eve@demo.com", "Eve", "Beginner", 500.0),
        ]

        for email, first, last, balance in demo_data:
            user = User(
                email=email,
                hashed_password=get_password_hash("demo123"),
                first_name=first,
                last_name=last,
                role="user",
                usdt_balance=balance,
                is_active=True,
            )
            db.add(user)
            demo_users.append(user)

        await db.flush()

        # Create sample trades
        cryptos = ["BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "ADA", "AVAX", "TRX", "TON", "LINK", "SHIB"]
        timeframes = [60, 300, 900, 1800]
        directions = ["UP", "DOWN"]

        for user in demo_users:
            num_trades = random.randint(5, 15)
            for _ in range(num_trades):
                crypto = random.choice(cryptos)
                direction = random.choice(directions)
                tf = random.choice(timeframes)
                stake = round(random.uniform(10, 500), 2)
                entry_price = round(random.uniform(100, 70000), 2)

                # Random time in past 7 days
                started = datetime.now(timezone.utc) - timedelta(
                    days=random.randint(0, 7),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                )
                expires = started + timedelta(seconds=tf)

                # 70% resolved, 30% still pending (only if expires in future)
                if expires < datetime.now(timezone.utc) and random.random() < 0.7:
                    status = random.choice([TradeStatus.WON, TradeStatus.LOST])
                    exit_price = entry_price * Decimal(str(random.uniform(0.95, 1.05)))
                    payout_rate = Decimal("1.85")

                    if status == TradeStatus.WON:
                        pl = Decimal(str(stake)) * (payout_rate - Decimal("1"))
                    else:
                        pl = -Decimal(str(stake))

                    trade = Trade(
                        user_id=user.id,
                        crypto_symbol=crypto,
                        direction=direction,
                        stake=Decimal(str(stake)),
                        timeframe_seconds=tf,
                        payout_rate=payout_rate,
                        entry_price=Decimal(str(entry_price)),
                        exit_price=exit_price,
                        started_at=started,
                        expires_at=expires,
                        resolved_at=expires,
                        status=status,
                        profit_loss=pl,
                    )
                else:
                    trade = Trade(
                        user_id=user.id,
                        crypto_symbol=crypto,
                        direction=direction,
                        stake=Decimal(str(stake)),
                        timeframe_seconds=tf,
                        payout_rate=Decimal("1.85"),
                        entry_price=Decimal(str(entry_price)),
                        started_at=started,
                        expires_at=expires if expires > datetime.now(timezone.utc) else datetime.now(timezone.utc) + timedelta(seconds=tf),
                        status=TradeStatus.PENDING,
                    )

                db.add(trade)

        # Add some transactions for demo users
        tx_types = [TransactionType.DEPOSIT, TransactionType.TRADE_WIN, TransactionType.TRADE_LOSS]
        for user in demo_users[:2]:
            for i in range(5):
                tx = Transaction(
                    user_id=user.id,
                    type=random.choice(tx_types),
                    amount=round(random.uniform(50, 1000), 2) if random.random() > 0.5 else round(random.uniform(-500, -50), 2),
                    currency="USDT",
                    balance_before=round(random.uniform(1000, 5000), 2),
                    balance_after=round(random.uniform(1000, 5000), 2),
                    description=f"Demo transaction {i+1}",
                )
                db.add(tx)

        await db.commit()
        print(f"Seeded successfully!")
        print(f"  Admin: admin@cryptex.local / admin123")
        print(f"  {len(demo_data)} demo users with trades")
        print(f"  Sample trades created for each user")


if __name__ == "__main__":
    asyncio.run(seed())
