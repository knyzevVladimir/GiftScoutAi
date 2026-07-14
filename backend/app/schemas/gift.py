"""Pydantic schemas for gift operations."""

from datetime import datetime

from pydantic import BaseModel, Field


class GiftBase(BaseModel):
    """Base gift schema."""
    
    name: str = Field(..., min_length=1, max_length=255)
    collection: str | None = Field(None, max_length=100)
    rarity: str | None = Field(None, max_length=50)
    background_color: str | None = Field(None, max_length=20)
    image_url: str | None = Field(None, max_length=500)


class GiftCreate(GiftBase):
    """Schema for creating a gift."""
    
    gift_id: str = Field(..., min_length=1, max_length=50)


class GiftUpdate(BaseModel):
    """Schema for updating a gift."""
    
    name: str | None = Field(None, min_length=1, max_length=255)
    collection: str | None = Field(None, max_length=100)
    rarity: str | None = Field(None, max_length=50)
    background_color: str | None = Field(None, max_length=20)
    image_url: str | None = Field(None, max_length=500)


class GiftResponse(GiftBase):
    """Schema for gift response."""
    
    id: int
    gift_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class GiftListResponse(BaseModel):
    """Schema for gift list response."""
    
    items: list[GiftResponse]
    total: int
    offset: int
    limit: int


class GiftSearchQuery(BaseModel):
    """Schema for gift search query."""
    
    query: str | None = None
    collection: str | None = None
    rarity: str | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)
