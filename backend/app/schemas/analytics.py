"""Pydantic schemas for analytics operations."""

from datetime import datetime

from decimal import Decimal

from pydantic import BaseModel, Field


class TrendResponse(BaseModel):
    """Schema for trend analysis response."""
    
    gift_id: int
    gift_name: str
    price_ton: Decimal | None
    price_usd: Decimal | None
    change_24h_pct: Decimal | None
    change_7d_pct: Decimal | None
    change_30d_pct: Decimal | None
    volume_24h: Decimal | None
    sales_count_24h: int | None
    trend: str = Field(..., pattern="^(up|down|stable)$")


class MarketStats(BaseModel):
    """Schema for market statistics."""
    
    total_gifts: int
    total_volume_24h: Decimal
    total_sales_24h: int
    avg_price_ton: Decimal
    top_collections: list[dict[str, str | int]]
    trending_gifts: list[dict[str, str | Decimal]]


class CollectionStats(BaseModel):
    """Schema for collection statistics."""
    
    collection: str
    gift_count: int
    avg_price_ton: Decimal
    volume_24h: Decimal
    change_24h_pct: Decimal


class AnalyticsQuery(BaseModel):
    """Schema for analytics query parameters."""
    
    hours: int = Field(default=24, ge=1, le=720)
    limit: int = Field(default=10, ge=1, le=100)
