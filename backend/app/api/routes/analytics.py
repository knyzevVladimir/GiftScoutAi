"""Analytics API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_analytics_service
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import AnalyticsQuery, CollectionStats, MarketStats, TrendResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/trends", response_model=list[TrendResponse])
async def get_trends(
    hours: Annotated[int, Query(ge=1, le=720)] = 24,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    analytics_service: AnalyticsService = Depends(get_analytics_service),
) -> list[TrendResponse]:
    """Get trending gifts based on price changes."""
    return await analytics_service.get_trends(hours=hours, limit=limit)


@router.get("/market-stats", response_model=MarketStats)
async def get_market_stats(
    hours: Annotated[int, Query(ge=1, le=720)] = 24,
    analytics_service: AnalyticsService = Depends(get_analytics_service),
) -> MarketStats:
    """Get overall market statistics."""
    return await analytics_service.get_market_stats(hours=hours)


@router.get("/collections/{collection}/stats", response_model=CollectionStats)
async def get_collection_stats(
    collection: str,
    hours: Annotated[int, Query(ge=1, le=720)] = 24,
    analytics_service: AnalyticsService = Depends(get_analytics_service),
) -> CollectionStats:
    """Get statistics for a specific collection."""
    try:
        return await analytics_service.get_collection_stats(collection, hours=hours)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
