"""Analytics service for market analysis."""

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.schemas.analytics import CollectionStats, MarketStats, TrendResponse


class AnalyticsService:
    """Service for analytics business logic."""
    
    def __init__(
        self,
        gift_repo: GiftRepository,
        price_repo: PriceRepository,
    ) -> None:
        """Initialize analytics service.
        
        Args:
            gift_repo: Gift repository
            price_repo: Price repository
        """
        self.gift_repo = gift_repo
        self.price_repo = price_repo
    
    async def get_trends(
        self,
        hours: int = 24,
        limit: int = 10,
    ) -> list[TrendResponse]:
        """Get trending gifts based on price changes.
        
        Args:
            hours: Time period in hours
            limit: Maximum number of results
            
        Returns:
            List of trending gifts
        """
        gifts = await self.gift_repo.get_all(limit=limit * 2)
        
        trends = []
        for gift in gifts:
            latest_price = await self.price_repo.get_latest_price(gift.id)
            if not latest_price or not latest_price.price_ton:
                continue
            
            change_24h = await self.price_repo.get_price_change(gift.id, hours=24)
            change_7d = await self.price_repo.get_price_change(gift.id, hours=168)
            change_30d = await self.price_repo.get_price_change(gift.id, hours=720)
            
            change_pct = change_24h["change_pct"]
            if change_pct and change_pct > 5:
                trend = "up"
            elif change_pct and change_pct < -5:
                trend = "down"
            else:
                trend = "stable"
            
            trends.append(
                TrendResponse(
                    gift_id=gift.id,
                    gift_name=gift.name,
                    price_ton=latest_price.price_ton,
                    price_usd=latest_price.price_usd,
                    change_24h_pct=change_24h["change_pct"],
                    change_7d_pct=change_7d["change_pct"],
                    change_30d_pct=change_30d["change_pct"],
                    volume_24h=latest_price.volume_24h,
                    sales_count_24h=latest_price.sales_count,
                    trend=trend,
                )
            )
        
        trends.sort(key=lambda x: x.change_24h_pct or Decimal(0), reverse=True)
        return trends[:limit]
    
    async def get_market_stats(self, hours: int = 24) -> MarketStats:
        """Get overall market statistics.
        
        Args:
            hours: Time period in hours
            
        Returns:
            Market statistics
        """
        total_gifts = await self.gift_repo.count()
        gifts = await self.gift_repo.get_all(limit=1000)
        
        total_volume = Decimal(0)
        total_sales = 0
        total_price = Decimal(0)
        price_count = 0
        
        for gift in gifts:
            latest_price = await self.price_repo.get_latest_price(gift.id)
            if latest_price:
                if latest_price.volume_24h:
                    total_volume += latest_price.volume_24h
                if latest_price.sales_count:
                    total_sales += latest_price.sales_count
                if latest_price.price_ton:
                    total_price += latest_price.price_ton
                    price_count += 1
        
        avg_price = total_price / price_count if price_count > 0 else Decimal(0)
        
        collections = await self.gift_repo.get_collections()
        top_collections = []
        for collection in collections[:5]:
            collection_gifts = await self.gift_repo.get_by_collection(collection, limit=100)
            top_collections.append(
                {"name": collection, "count": len(collection_gifts)}
            )
        
        trends = await self.get_trends(hours=hours, limit=5)
        trending_gifts = [
            {"name": t.gift_name, "price_ton": t.price_ton} for t in trends
        ]
        
        return MarketStats(
            total_gifts=total_gifts,
            total_volume_24h=total_volume,
            total_sales_24h=total_sales,
            avg_price_ton=avg_price,
            top_collections=top_collections,
            trending_gifts=trending_gifts,
        )
    
    async def get_collection_stats(
        self,
        collection: str,
        hours: int = 24,
    ) -> CollectionStats:
        """Get statistics for a specific collection.
        
        Args:
            collection: Collection name
            hours: Time period in hours
            
        Returns:
            Collection statistics
        """
        gifts = await self.gift_repo.get_by_collection(collection, limit=1000)
        
        if not gifts:
            raise ValueError(f"Collection {collection} not found")
        
        gift_count = len(gifts)
        total_volume = Decimal(0)
        total_price = Decimal(0)
        price_count = 0
        
        for gift in gifts:
            latest_price = await self.price_repo.get_latest_price(gift.id)
            if latest_price:
                if latest_price.volume_24h:
                    total_volume += latest_price.volume_24h
                if latest_price.price_ton:
                    total_price += latest_price.price_ton
                    price_count += 1
        
        avg_price = total_price / price_count if price_count > 0 else Decimal(0)
        
        total_change = Decimal(0)
        change_count = 0
        for gift in gifts:
            change = await self.price_repo.get_price_change(gift.id, hours=hours)
            if change["change_pct"]:
                total_change += change["change_pct"]
                change_count += 1
        
        change_pct = total_change / change_count if change_count > 0 else Decimal(0)
        
        return CollectionStats(
            collection=collection,
            gift_count=gift_count,
            avg_price_ton=avg_price,
            volume_24h=total_volume,
            change_24h_pct=change_pct,
        )
    
    async def calculate_rarity_score(self, gift_id: int) -> float:
        """Calculate rarity score for a gift based on scarcity.
        
        Args:
            gift_id: Gift ID
            
        Returns:
            Rarity score (0-100)
        """
        gift = await self.gift_repo.get(gift_id)
        if not gift or not gift.rarity:
            return 50.0
        
        same_rarity_gifts = await self.gift_repo.get_by_rarity(gift.rarity)
        total_gifts = await self.gift_repo.count()
        
        if total_gifts == 0:
            return 50.0
        
        rarity_count = len(same_rarity_gifts)
        score = (1 - (rarity_count / total_gifts)) * 100
        return max(0.0, min(100.0, score))
