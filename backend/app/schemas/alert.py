"""Pydantic schemas for alert operations."""

from datetime import datetime

from decimal import Decimal

from pydantic import BaseModel, Field


class AlertBase(BaseModel):
    """Base alert schema."""
    
    trigger_price: Decimal = Field(..., gt=0, decimal_places=8)


class AlertCreate(AlertBase):
    """Schema for creating an alert."""
    
    user_id: int = Field(..., gt=0)
    gift_id: int = Field(..., gt=0)


class AlertResponse(AlertBase):
    """Schema for alert response."""
    
    id: int
    user_id: int
    gift_id: int
    triggered_at: datetime | None
    sent: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AlertListResponse(BaseModel):
    """Schema for alert list response."""
    
    items: list[AlertResponse]
    total: int
    offset: int
    limit: int
