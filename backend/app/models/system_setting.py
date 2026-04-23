"""System settings for configurable parameters."""

from datetime import datetime, timezone

from sqlalchemy import Column, String, Float, DateTime, Text, Integer

from app.database import Base


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)
    value_type = Column(String(20), default="string")  # string, float, int, bool, json
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))
    updated_by = Column(String(255), nullable=True)
