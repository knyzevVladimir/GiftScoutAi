"""Gift API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_gift_service
from app.services.gift_service import GiftService
from app.schemas.gift import (
    GiftListResponse,
    GiftResponse,
    GiftSearchQuery,
)
from app.schemas.price import PriceHistoryResponse

router = APIRouter(prefix="/gifts", tags=["gifts"])


@router.get("", response_model=GiftListResponse)
async def list_gifts(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    gift_service: GiftService = Depends(get_gift_service),
) -> GiftListResponse:
    """List all gifts with pagination."""
    gifts = await gift_service.gift_repo.get_all(offset=offset, limit=limit)
    total = await gift_service.gift_repo.count()
    
    return GiftListResponse(
        items=gifts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/{gift_id}", response_model=GiftResponse)
async def get_gift(
    gift_id: int,
    gift_service: GiftService = Depends(get_gift_service),
) -> GiftResponse:
    """Get gift by ID."""
    gift = await gift_service.get_gift(gift_id)
    if not gift:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gift {gift_id} not found",
        )
    return gift


@router.get("/search/query", response_model=GiftListResponse)
async def search_gifts(
    query: Annotated[str | None, Query()] = None,
    collection: Annotated[str | None, Query()] = None,
    rarity: Annotated[str | None, Query()] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    gift_service: GiftService = Depends(get_gift_service),
) -> GiftListResponse:
    """Search gifts with filters."""
    gifts = await gift_service.search_gifts(
        query=query,
        collection=collection,
        rarity=rarity,
        offset=offset,
        limit=limit,
    )
    
    total = len(gifts)
    
    return GiftListResponse(
        items=gifts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/collection/{collection}", response_model=GiftListResponse)
async def get_gifts_by_collection(
    collection: str,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    gift_service: GiftService = Depends(get_gift_service),
) -> GiftListResponse:
    """Get gifts by collection."""
    gifts = await gift_service.gift_repo.get_by_collection(collection, offset=offset, limit=limit)
    total = len(gifts)
    
    return GiftListResponse(
        items=gifts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/rarity/{rarity}", response_model=GiftListResponse)
async def get_gifts_by_rarity(
    rarity: str,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    gift_service: GiftService = Depends(get_gift_service),
) -> GiftListResponse:
    """Get gifts by rarity."""
    gifts = await gift_service.gift_repo.get_by_rarity(rarity, offset=offset, limit=limit)
    total = len(gifts)
    
    return GiftListResponse(
        items=gifts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/{gift_id}/prices", response_model=PriceHistoryResponse)
async def get_gift_price_history(
    gift_id: int,
    hours: Annotated[int, Query(ge=1, le=720)] = 24,
    gift_service: GiftService = Depends(get_gift_service),
) -> PriceHistoryResponse:
    """Get price history for a gift."""
    gift = await gift_service.get_gift(gift_id)
    if not gift:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gift {gift_id} not found",
        )
    
    prices = await gift_service.price_repo.get_price_history(gift_id, hours=hours)
    change_data = await gift_service.price_repo.get_price_change(gift_id, hours=hours)
    
    return PriceHistoryResponse(
        gift_id=gift_id,
        prices=prices,
        change_pct=change_data["change_pct"],
        change_abs=change_data["change_abs"],
    )


@router.get("/metadata/collections", response_model=list[str])
async def get_collections(
    gift_service: GiftService = Depends(get_gift_service),
) -> list[str]:
    """Get all unique collections."""
    return await gift_service.get_collections()


@router.get("/metadata/rarities", response_model=list[str])
async def get_rarities(
    gift_service: GiftService = Depends(get_gift_service),
) -> list[str]:
    """Get all unique rarities."""
    return await gift_service.get_rarities()
