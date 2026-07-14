"""Gift repository for gift operations."""

from typing import Optional

from sqlalchemy import Select, select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gift import Gift
from app.repositories.base import BaseRepository


class GiftRepository(BaseRepository[Gift]):
    """Repository for gift operations."""
    
    def __init__(self, session: AsyncSession) -> None:
        """Initialize gift repository.
        
        Args:
            session: Async database session
        """
        super().__init__(Gift, session)
    
    async def get_by_gift_id(self, gift_id: str) -> Optional[Gift]:
        """Get gift by gift_id.
        
        Args:
            gift_id: Unique gift identifier
            
        Returns:
            Gift or None
        """
        return await self.get_by_field("gift_id", gift_id)
    
    async def search(
        self,
        query: str | None = None,
        collection: str | None = None,
        rarity: str | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Gift]:
        """Search gifts with filters.
        
        Args:
            query: Search query for name
            collection: Filter by collection
            rarity: Filter by rarity
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of gifts
        """
        stmt: Select = select(Gift)
        
        if query:
            stmt = stmt.where(Gift.name.ilike(f"%{query}%"))
        
        if collection:
            stmt = stmt.where(Gift.collection == collection)
        
        if rarity:
            stmt = stmt.where(Gift.rarity == rarity)
        
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_by_collection(
        self,
        collection: str,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Gift]:
        """Get gifts by collection.
        
        Args:
            collection: Collection name
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of gifts
        """
        stmt = select(Gift).where(Gift.collection == collection).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_by_rarity(
        self,
        rarity: str,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Gift]:
        """Get gifts by rarity.
        
        Args:
            rarity: Rarity level
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of gifts
        """
        stmt = select(Gift).where(Gift.rarity == rarity).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_collections(self) -> list[str]:
        """Get all unique collections.
        
        Returns:
            List of collection names
        """
        stmt = select(Gift.collection).distinct().where(Gift.collection.isnot(None))
        result = await self.session.execute(stmt)
        return [row[0] for row in result.all() if row[0]]
    
    async def get_rarities(self) -> list[str]:
        """Get all unique rarities.
        
        Returns:
            List of rarity levels
        """
        stmt = select(Gift.rarity).distinct().where(Gift.rarity.isnot(None))
        result = await self.session.execute(stmt)
        return [row[0] for row in result.all() if row[0]]
