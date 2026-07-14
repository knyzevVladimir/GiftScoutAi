"""Pydantic schemas for API validation."""

from app.schemas.alert import AlertCreate, AlertListResponse, AlertResponse
from app.schemas.analytics import (
    AnalyticsQuery,
    CollectionStats,
    MarketStats,
    TrendResponse,
)
from app.schemas.gift import (
    GiftCreate,
    GiftListResponse,
    GiftResponse,
    GiftSearchQuery,
    GiftUpdate,
)
from app.schemas.price import (
    PriceChangeResponse,
    PriceCreate,
    PriceHistoryResponse,
    PriceResponse,
)
from app.schemas.user import UserCreate, UserResponse, UserUpdate, WatchlistUpdate

__all__ = [
    # Gift schemas
    "GiftCreate",
    "GiftUpdate",
    "GiftResponse",
    "GiftListResponse",
    "GiftSearchQuery",
    # Price schemas
    "PriceCreate",
    "PriceResponse",
    "PriceHistoryResponse",
    "PriceChangeResponse",
    # User schemas
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "WatchlistUpdate",
    # Alert schemas
    "AlertCreate",
    "AlertResponse",
    "AlertListResponse",
    # Analytics schemas
    "TrendResponse",
    "MarketStats",
    "CollectionStats",
    "AnalyticsQuery",
]

