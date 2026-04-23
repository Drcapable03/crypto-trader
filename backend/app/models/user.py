"""User model."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)

    # Balances (USDT is primary trading balance)
    usdt_balance = Column(Float, default=1000.0, nullable=False)
    btc_balance = Column(Float, default=0.0, nullable=False)
    eth_balance = Column(Float, default=0.0, nullable=False)
    sol_balance = Column(Float, default=0.0, nullable=False)
    xrp_balance = Column(Float, default=0.0, nullable=False)
    bnb_balance = Column(Float, default=0.0, nullable=False)
    doge_balance = Column(Float, default=0.0, nullable=False)
    ada_balance = Column(Float, default=0.0, nullable=False)
    avax_balance = Column(Float, default=0.0, nullable=False)
    trx_balance = Column(Float, default=0.0, nullable=False)
    ton_balance = Column(Float, default=0.0, nullable=False)
    link_balance = Column(Float, default=0.0, nullable=False)
    shib_balance = Column(Float, default=0.0, nullable=False)

    # 2FA
    totp_secret = Column(String(32), nullable=True)
    totp_enabled = Column(Boolean, default=False, nullable=False)

    # Role & Status
    role = Column(String(20), default="user", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), 
                        onupdate=lambda: datetime.now(timezone.utc))
    last_login = Column(DateTime(timezone=True), nullable=True)

    @property
    def full_name(self) -> str:
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email.split("@")[0]

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"
