"""Sales history model for individual transaction tracking."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class SalesHistory(Base, TimestampMixin):
    """Sales history model for individual transaction tracking."""
    
    __tablename__ = "sales_history"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    gift_id: Mapped[int] = mapped_column(
        ForeignKey("gifts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    telegram_gift_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    collection_id: Mapped[int | None] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"),
        index=True,
    )
    
    # Transaction details
    price: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    sale_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    unix_timestamp: Mapped[int | None] = mapped_column(BigInteger)
    
    # Additional context
    is_best_deal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Relationships
    gift: Mapped["Gift"] = relationship(
        "Gift",
        back_populates="sales_history",
    )
    collection: Mapped["Collection"] = relationship(
        "Collection",
        back_populates="sales_history",
    )
    
    # Indexes
    __table_args__ = (
        Index("idx_sales_gift", "gift_id", "sale_time"),
        Index("idx_sales_collection", "collection_id", "sale_time"),
        Index("idx_sales_time", "sale_time"),
        Index("idx_sales_provider", "provider", "sale_time"),
    )
    
    def __repr__(self) -> str:
        return f"<SalesHistory(id={self.id}, gift_id={self.gift_id}, price={self.price}, provider={self.provider})>"
