"""Transaction/Balance ledger model."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    trade_id = Column(UUID(as_uuid=True), ForeignKey("trades.id", ondelete="SET NULL"), nullable=True, index=True)

    # Transaction details
    type = Column(String(30), nullable=False)  # deposit, withdrawal, trade_win, trade_loss, trade_stake, admin_adjustment
    amount = Column(Numeric(20, 8), nullable=False)  # positive = credit, negative = debit
    currency = Column(String(10), default="USDT", nullable=False)

    # Balance snapshots
    balance_before = Column(Numeric(20, 8), nullable=False)
    balance_after = Column(Numeric(20, 8), nullable=False)

    # Metadata
    description = Column(Text, nullable=True)
    reference_id = Column(String(100), nullable=True)
    metadata_json = Column(Text, nullable=True)  # JSON string for extra data

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", backref="transactions")
    trade = relationship("Trade", back_populates="transactions")
