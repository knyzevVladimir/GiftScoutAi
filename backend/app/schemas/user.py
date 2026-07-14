"""Pydantic schemas for user operations."""

from datetime import datetime

from decimal import Decimal

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """Base user schema."""
    
    username: str | None = Field(None, max_length=100)
    notification_threshold: Decimal | None = Field(None, ge=0, decimal_places=8)


class UserCreate(UserBase):
    """Schema for creating a user."""
    
    telegram_id: int = Field(..., gt=0)


class UserUpdate(BaseModel):
    """Schema for updating a user."""
    
    username: str | None = Field(None, max_length=100)
    notification_threshold: Decimal | None = Field(None, ge=0, decimal_places=8)


class UserResponse(UserBase):
    """Schema for user response."""
    
    id: int
    telegram_id: int
    watchlist: list[int]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WatchlistUpdate(BaseModel):
    """Schema for updating watchlist."""
    
    gift_id: int = Field(..., gt=0)
    action: str = Field(..., pattern="^(add|remove)$")
