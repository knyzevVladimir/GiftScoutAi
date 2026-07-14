"""Gift price model for time-series data (TimescaleDB hypertable)."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class GiftPrice(Base):
    """Gift price time-series model (TimescaleDB hypertable)."""
    
    __tablename__ = "gift_prices"
    
    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        primary_key=True,
        nullable=False,
    )
    gift_id: Mapped[int] = mapped_column(
        ForeignKey("gifts.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )
    collection_id: Mapped[int] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"),
        nullable=False,
    )
    
    # Provider-specific prices
    price_getgems: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    price_mrkt: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    price_portals: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    price_tonnel: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Aggregated metrics
    floor_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    avg_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Volume metrics
    sales_count_24h: Mapped[int | None] = mapped_column()
    volume_24h: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Market data
    model_floor: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    collection_floor: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    
    # Indexes for time-series queries
    __table_args__ = (
        Index("idx_gift_prices_gift_time", "gift_id", "time"),
        Index("idx_gift_prices_collection_time", "collection_id", "time"),
        Index("idx_gift_prices_time", "time"),
    )
    
    def __repr__(self) -> str:
        return f"<GiftPrice(time={self.time}, gift_id={self.gift_id}, floor_price={self.floor_price})>"
