"""Gift attribute model for gift attributes (MODEL, BACKDROP, SYMBOL)."""

from decimal import Decimal

from sqlalchemy import ForeignKey, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class GiftAttribute(Base):
    """Gift attribute model for MODEL, BACKDROP, SYMBOL attributes."""
    
    __tablename__ = "gift_attributes"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    gift_id: Mapped[int] = mapped_column(
        ForeignKey("gifts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attribute_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    attribute_name: Mapped[str] = mapped_column(String(100), nullable=False)
    rarity_percent: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    media_url: Mapped[str | None] = mapped_column(Text)
    
    # Relationships
    gift: Mapped["Gift"] = relationship(
        "Gift",
        back_populates="attributes",
    )
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint("gift_id", "attribute_type", "attribute_name", name="uq_gift_attribute"),
        Index("idx_gift_attributes_gift", "gift_id"),
        Index("idx_gift_attributes_type", "attribute_type"),
    )
    
    def __repr__(self) -> str:
        return f"<GiftAttribute(id={self.id}, gift_id={self.gift_id}, attribute_type={self.attribute_type}, attribute_name={self.attribute_name})>"
