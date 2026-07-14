"""Price repository for time-series price data."""

from datetime import datetime, timedelta

from decimal import Decimal

from sqlalchemy import Select, select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gift_price import GiftPrice
from app.repositories.base import BaseRepository


class PriceRepository(BaseRepository[GiftPrice]):
    """Repository for gift price time-series data."""
    
    def __init__(self, session: AsyncSession) -> None:
        """Initialize price repository.
        
        Args:
            session: Async database session
        """
        super().__init__(GiftPrice, session)
    
    async def get_latest_price(self, gift_id: int) -> GiftPrice | None:
        """Get latest price for a gift.
        
        Args:
            gift_id: Gift ID
            
        Returns:
            Latest price or None
        """
        stmt = (
            select(GiftPrice)
            .where(GiftPrice.gift_id == gift_id)
            .order_by(desc(GiftPrice.time))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_price_history(
        self,
        gift_id: int,
        hours: int = 24,
        limit: int = 1000,
    ) -> list[GiftPrice]:
        """Get price history for a gift.
        
        Args:
            gift_id: Gift ID
            hours: Number of hours of history
            limit: Maximum number of records
            
        Returns:
            List of price records
        """
        since = datetime.utcnow() - timedelta(hours=hours)
        stmt = (
            select(GiftPrice)
            .where(
                and_(
                    GiftPrice.gift_id == gift_id,
                    GiftPrice.time >= since,
                )
            )
            .order_by(desc(GiftPrice.time))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def create_price(
        self,
        gift_id: int,
        price_ton: Decimal | None = None,
        price_usd: Decimal | None = None,
        volume_24h: Decimal | None = None,
        sales_count: int | None = None,
        floor_price: Decimal | None = None,
    ) -> GiftPrice:
        """Create a new price record.
        
        Args:
            gift_id: Gift ID
            price_ton: Price in TON
            price_usd: Price in USD
            volume_24h: 24h volume
            sales_count: Number of sales
            floor_price: Floor price
            
        Returns:
            Created price record
        """
        price = GiftPrice(
            time=datetime.utcnow(),
            gift_id=gift_id,
            price_ton=price_ton,
            price_usd=price_usd,
            volume_24h=volume_24h,
            sales_count=sales_count,
            floor_price=floor_price,
        )
        return await self.create(price)
    
    async def get_price_at_time(
        self,
        gift_id: int,
        timestamp: datetime,
    ) -> GiftPrice | None:
        """Get price closest to a specific time.
        
        Args:
            gift_id: Gift ID
            timestamp: Target timestamp
            
        Returns:
            Price record or None
        """
        stmt = (
            select(GiftPrice)
            .where(
                and_(
                    GiftPrice.gift_id == gift_id,
                    GiftPrice.time <= timestamp,
                )
            )
            .order_by(desc(GiftPrice.time))
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_price_change(
        self,
        gift_id: int,
        hours: int = 24,
    ) -> dict[str, Decimal | None]:
        """Calculate price change over time period.
        
        Args:
            gift_id: Gift ID
            hours: Time period in hours
            
        Returns:
            Dictionary with change data
        """
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Get current price
        current = await self.get_latest_price(gift_id)
        if not current or not current.price_ton:
            return {"change_pct": None, "change_abs": None}
        
        # Get historical price
        historical = await self.get_price_at_time(gift_id, since)
        if not historical or not historical.price_ton:
            return {"change_pct": None, "change_abs": None}
        
        change_abs = current.price_ton - historical.price_ton
        change_pct = (change_abs / historical.price_ton) * 100 if historical.price_ton != 0 else Decimal(0)
        
        return {
            "change_pct": change_pct,
            "change_abs": change_abs,
        }
