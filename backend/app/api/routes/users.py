"""User API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_user_service
from app.services.user_service import UserService
from app.schemas.user import UserResponse, UserUpdate, WatchlistUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/telegram/{telegram_id}", response_model=UserResponse)
async def get_user_by_telegram_id(
    telegram_id: int,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Get user by Telegram ID."""
    user = await user_service.get_user_by_telegram_id(telegram_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with telegram_id {telegram_id} not found",
        )
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Get user by ID."""
    user = await user_service.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Update user profile."""
    user = await user_service.update_user(user_id, user_update)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return user


@router.post("/{user_id}/watchlist", response_model=UserResponse)
async def update_watchlist(
    user_id: int,
    watchlist_update: WatchlistUpdate,
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Add or remove gift from user's watchlist."""
    user = await user_service.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    
    if watchlist_update.action == "add":
        user = await user_service.add_to_watchlist(user_id, watchlist_update.gift_id)
    elif watchlist_update.action == "remove":
        user = await user_service.remove_from_watchlist(user_id, watchlist_update.gift_id)
    
    return user
