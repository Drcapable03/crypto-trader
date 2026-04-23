"""Trade model for binary options."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Trade(Base):
    __tablename__ = "trades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Trade details
    crypto_symbol = Column(String(10), nullable=False, index=True)
    direction = Column(String(10), nullable=False)  # "UP" or "DOWN"
    stake = Column(Numeric(20, 8), nullable=False)
    timeframe_seconds = Column(Integer, nullable=False)  # 60, 300, 900, 1800
    payout_rate = Column(Numeric(5, 2), nullable=False)  # e.g. 1.78

    # Prices
    entry_price = Column(Numeric(20, 8), nullable=False)
    exit_price = Column(Numeric(20, 8), nullable=True)

    # Timing
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Outcome
    status = Column(String(20), default="pending", nullable=False, index=True)  # pending, won, lost, cancelled
    profit_loss = Column(Numeric(20, 8), nullable=True)  # positive for win, negative for loss, 0 for cancelled

    # Metadata
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", backref="trades")
    transactions = relationship("Transaction", back_populates="trade", cascade="all, delete-orphan")
