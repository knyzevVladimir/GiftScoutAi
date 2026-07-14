"""Gift model for Telegram Gifts NFT."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Gift(Base, TimestampMixin):
    """Gift NFT model."""
    
    __tablename__ = "gifts"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    collection_id: Mapped[int | None] = mapped_column(
        ForeignKey("collections.id", ondelete="CASCADE"),
        index=True,
    )
    
    # Telegram gift identifiers
    telegram_gift_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    telegram_gift_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    telegram_gift_number: Mapped[int | None] = mapped_column()
    telegram_gift_title: Mapped[str | None] = mapped_column(String(255))
    telegram_nft_url: Mapped[str | None] = mapped_column(Text)
    
    # Media
    image_url: Mapped[str | None] = mapped_column(Text)
    lottie_url: Mapped[str | None] = mapped_column(Text)
    
    # Rarity information
    rarity_tier: Mapped[str | None] = mapped_column(String(50))
    rarity_score: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    rarity_index: Mapped[Decimal | None] = mapped_column(Numeric(20, 10))
    
    # Market data
    current_floor_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    last_sale_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    last_sale_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    
    # Metadata
    total_amount: Mapped[int | None] = mapped_column()
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_upgraded: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Relationships
    collection: Mapped["Collection"] = relationship(
        "Collection",
        back_populates="gifts",
    )
    attributes: Mapped[list["GiftAttribute"]] = relationship(
        "GiftAttribute",
        back_populates="gift",
        cascade="all, delete-orphan",
    )
    sales_history: Mapped[list["SalesHistory"]] = relationship(
        "SalesHistory",
        back_populates="gift",
        cascade="all, delete-orphan",
    )
    
    # Indexes
    __table_args__ = (
        Index("idx_gifts_collection", "collection_id"),
        Index("idx_gifts_telegram_id", "telegram_gift_id"),
        Index("idx_gifts_name", "telegram_gift_name"),
        Index("idx_gifts_rarity", "rarity_score"),
        Index("idx_gifts_floor_price", "current_floor_price"),
    )
    
    def __repr__(self) -> str:
        return f"<Gift(id={self.id}, telegram_gift_id={self.telegram_gift_id}, telegram_gift_name={self.telegram_gift_name})>"
