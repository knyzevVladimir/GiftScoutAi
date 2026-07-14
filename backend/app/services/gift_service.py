"""Gift service for gift operations."""

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.gift import Gift
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.schemas.gift import GiftCreate, GiftUpdate


class GiftService:
    """Service for gift business logic."""
    
    def __init__(
        self,
        gift_repo: GiftRepository,
        price_repo: PriceRepository,
    ) -> None:
        """Initialize gift service.
        
        Args:
            gift_repo: Gift repository
            price_repo: Price repository
        """
        self.gift_repo = gift_repo
        self.price_repo = price_repo
    
    async def get_gift(self, gift_id: int) -> Optional[Gift]:
        """Get gift by ID.
        
        Args:
            gift_id: Gift ID
            
        Returns:
            Gift or None
        """
        return await self.gift_repo.get(gift_id)
    
    async def get_gift_by_external_id(self, external_id: str) -> Optional[Gift]:
        """Get gift by external gift_id.
        
        Args:
            external_id: External gift identifier
            
        Returns:
            Gift or None
        """
        return await self.gift_repo.get_by_gift_id(external_id)
    
    async def create_gift(self, gift_create: GiftCreate) -> Gift:
        """Create a new gift.
        
        Args:
            gift_create: Gift creation data
            
        Returns:
            Created gift
        """
        # Check if gift with external_id already exists
        existing = await self.gift_repo.get_by_gift_id(gift_create.gift_id)
        if existing:
            return existing
        
        gift = Gift(
            gift_id=gift_create.gift_id,
            name=gift_create.name,
            collection=gift_create.collection,
            rarity=gift_create.rarity,
            background_color=gift_create.background_color,
            image_url=gift_create.image_url,
        )
        return await self.gift_repo.create(gift)
    
    async def update_gift(self, gift_id: int, gift_update: GiftUpdate) -> Optional[Gift]:
        """Update gift.
        
        Args:
            gift_id: Gift ID
            gift_update: Gift update data
            
        Returns:
            Updated gift or None
        """
        gift = await self.gift_repo.get(gift_id)
        if not gift:
            return None
        
        if gift_update.name is not None:
            gift.name = gift_update.name
        if gift_update.collection is not None:
            gift.collection = gift_update.collection
        if gift_update.rarity is not None:
            gift.rarity = gift_update.rarity
        if gift_update.background_color is not None:
            gift.background_color = gift_update.background_color
        if gift_update.image_url is not None:
            gift.image_url = gift_update.image_url
        
        return await self.gift_repo.update(gift)
    
    async def search_gifts(
        self,
        query: Optional[str] = None,
        collection: Optional[str] = None,
        rarity: Optional[str] = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Gift]:
        """Search gifts with filters.
        
        Args:
            query: Search query
            collection: Filter by collection
            rarity: Filter by rarity
            offset: Pagination offset
            limit: Pagination limit
            
        Returns:
            List of gifts
        """
        return await self.gift_repo.search(
            query=query,
            collection=collection,
            rarity=rarity,
            offset=offset,
            limit=limit,
        )
    
    async def get_gift_with_price(self, gift_id: int) -> Optional[dict]:
        """Get gift with latest price.
        
        Args:
            gift_id: Gift ID
            
        Returns:
            Dictionary with gift and price data or None
        """
        gift = await self.gift_repo.get(gift_id)
        if not gift:
            return None
        
        latest_price = await self.price_repo.get_latest_price(gift_id)
        
        return {
            "gift": gift,
            "price": latest_price,
        }
    
    async def get_collections(self) -> list[str]:
        """Get all unique collections.
        
        Returns:
            List of collection names
        """
        return await self.gift_repo.get_collections()
    
    async def get_rarities(self) -> list[str]:
        """Get all unique rarities.
        
        Returns:
            List of rarity levels
        """
        return await self.gift_repo.get_rarities()
