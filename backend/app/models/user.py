"""User model for Telegram bot users."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import ARRAY, BigInteger, Boolean, DateTime, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model for Telegram bot users."""
    
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True,
    )
    telegram_username: Mapped[str | None] = mapped_column(String(100), index=True)
    first_name: Mapped[str | None] = mapped_column(String(100))
    last_name: Mapped[str | None] = mapped_column(String(100))
    
    # Preferences
    language_code: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)
    
    # Subscription
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    subscription_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Stats
    alerts_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    queries_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Watchlist (temporary - should be separate table per architecture)
    watchlist: Mapped[list[int]] = mapped_column(ARRAY(Integer), default=list)
    notification_threshold: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Indexes
    __table_args__ = (
        Index("idx_users_telegram", "telegram_id"),
        Index("idx_users_username", "telegram_username"),
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, telegram_username={self.telegram_username})>"
