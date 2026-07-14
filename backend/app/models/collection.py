"""Collection model for Telegram Gift collections."""

from decimal import Decimal

from sqlalchemy import Boolean, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Collection(Base, TimestampMixin):
    """Collection model for Telegram Gift collections."""
    
    __tablename__ = "collections"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    short_name: Mapped[str | None] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(Text)
    total_supply: Mapped[int | None] = mapped_column()
    unique_owners: Mapped[int | None] = mapped_column()
    floor_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    market_cap: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    volume_24h: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    health_index: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    is_premarket: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Relationships
    gifts: Mapped[list["Gift"]] = relationship(
        "Gift",
        back_populates="collection",
        cascade="all, delete-orphan",
    )
    sales_history: Mapped[list["SalesHistory"]] = relationship(
        "SalesHistory",
        back_populates="collection",
        cascade="all, delete-orphan",
    )
    
    # Indexes
    __table_args__ = (
        Index("idx_collections_name", "name"),
        Index("idx_collections_floor", "floor_price"),
        Index("idx_collections_volume", "volume_24h"),
    )
    
    def __repr__(self) -> str:
        return f"<Collection(id={self.id}, name={self.name}, short_name={self.short_name})>"
