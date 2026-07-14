"""Pydantic schemas for price operations."""

from datetime import datetime

from decimal import Decimal

from pydantic import BaseModel, Field


class PriceBase(BaseModel):
    """Base price schema."""
    
    price_ton: Decimal | None = Field(None, ge=0, decimal_places=8)
    price_usd: Decimal | None = Field(None, ge=0, decimal_places=2)
    volume_24h: Decimal | None = Field(None, ge=0, decimal_places=8)
    sales_count: int | None = Field(None, ge=0)
    floor_price: Decimal | None = Field(None, ge=0, decimal_places=8)


class PriceCreate(PriceBase):
    """Schema for creating a price record."""
    
    gift_id: int


class PriceResponse(PriceBase):
    """Schema for price response."""
    
    id: int
    gift_id: int
    time: datetime
    
    class Config:
        from_attributes = True


class PriceHistoryResponse(BaseModel):
    """Schema for price history response."""
    
    gift_id: int
    prices: list[PriceResponse]
    change_pct: Decimal | None
    change_abs: Decimal | None


class PriceChangeResponse(BaseModel):
    """Schema for price change response."""
    
    change_pct: Decimal | None
    change_abs: Decimal | None
