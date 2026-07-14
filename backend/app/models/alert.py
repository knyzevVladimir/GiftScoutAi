"""Alert model for user price alerts."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Alert(Base, TimestampMixin):
    """Alert model for user price notifications."""
    
    __tablename__ = "alerts"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    gift_id: Mapped[int] = mapped_column(
        ForeignKey("gifts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Alert configuration
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)
    threshold_value: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_triggered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    triggered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    triggered_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Notification
    notification_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notification_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Expiration
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Indexes
    __table_args__ = (
        Index("idx_alerts_user", "user_id"),
        Index("idx_alerts_gift", "gift_id"),
        Index("idx_alerts_active", "is_active", "is_triggered"),
    )
    
    def __repr__(self) -> str:
        return f"<Alert(id={self.id}, user_id={self.user_id}, gift_id={self.gift_id}, alert_type={self.alert_type})>"
