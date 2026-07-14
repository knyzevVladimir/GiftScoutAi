"""Gift sync service for syncing gifts from external API."""

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.schemas.gift import GiftCreate
from app.services.external_api import GiftAssetAPIClient
from app.services.gift_service import GiftService

logger = get_logger(__name__)


class GiftSyncService:
    """Service for syncing gifts from external API."""
    
    def __init__(
        self,
        gift_service: GiftService,
        price_repo: PriceRepository,
        api_client: GiftAssetAPIClient,
    ) -> None:
        """Initialize gift sync service.
        
        Args:
            gift_service: Gift service
            price_repo: Price repository
            api_client: External API client
        """
        self.gift_service = gift_service
        self.price_repo = price_repo
        self.api_client = api_client
    
    async def sync_all_gifts(self, limit: int = 1000) -> dict:
        """Sync all gifts from external API.
        
        Args:
            limit: Maximum number of gifts to sync
            
        Returns:
            Sync statistics
        """
        logger.info("Starting gift sync", limit=limit)
        
        created = 0
        updated = 0
        errors = 0
        
        offset = 0
        batch_size = 100
        
        while offset < limit:
            try:
                gifts_data = await self.api_client.get_gifts(offset=offset, limit=batch_size)
                
                if not gifts_data:
                    break
                
                for gift_data in gifts_data:
                    try:
                        gift_create = GiftCreate(
                            gift_id=gift_data["gift_id"],
                            name=gift_data["name"],
                            collection=gift_data.get("collection"),
                            rarity=gift_data.get("rarity"),
                            background_color=gift_data.get("background_color"),
                            image_url=gift_data.get("image_url"),
                        )
                        
                        existing = await self.gift_service.get_gift_by_external_id(gift_create.gift_id)
                        if existing:
                            updated += 1
                        else:
                            await self.gift_service.create_gift(gift_create)
                            created += 1
                            
                    except Exception as e:
                        logger.error(
                            "Failed to sync gift",
                            gift_id=gift_data.get("gift_id"),
                            error=str(e),
                        )
                        errors += 1
                
                offset += batch_size
                
            except Exception as e:
                logger.error("Failed to fetch gifts batch", offset=offset, error=str(e))
                errors += 1
                break
        
        logger.info(
            "Gift sync completed",
            created=created,
            updated=updated,
            errors=errors,
        )
        
        return {
            "created": created,
            "updated": updated,
            "errors": errors,
            "total": created + updated,
        }
    
    async def sync_gift_prices(self, gift_id: int, hours: int = 24) -> dict:
        """Sync price history for a specific gift.
        
        Args:
            gift_id: Gift ID
            hours: Time period in hours
            
        Returns:
            Sync statistics
        """
        gift = await self.gift_service.get_gift(gift_id)
        if not gift:
            logger.warning("Gift not found for price sync", gift_id=gift_id)
            return {"created": 0, "errors": 1}
        
        logger.info("Starting price sync", gift_id=gift_id, hours=hours)
        
        try:
            prices_data = await self.api_client.get_gift_prices(gift.gift_id, hours=hours)
            
            created = 0
            for price_data in prices_data:
                try:
                    await self.price_repo.create_price(
                        gift_id=gift_id,
                        price_ton=Decimal(str(price_data.get("price_ton"))),
                        price_usd=Decimal(str(price_data.get("price_usd"))),
                        volume_24h=Decimal(str(price_data.get("volume_24h", 0))),
                        sales_count=price_data.get("sales_count"),
                        floor_price=Decimal(str(price_data.get("floor_price"))),
                    )
                    created += 1
                except Exception as e:
                    logger.error(
                        "Failed to sync price",
                        gift_id=gift_id,
                        error=str(e),
                    )
            
            logger.info("Price sync completed", gift_id=gift_id, created=created)
            
            return {"created": created, "errors": 0}
            
        except Exception as e:
            logger.error("Failed to sync gift prices", gift_id=gift_id, error=str(e))
            return {"created": 0, "errors": 1}
    
    async def sync_all_prices(self, hours: int = 24) -> dict:
        """Sync prices for all gifts.
        
        Args:
            hours: Time period in hours
            
        Returns:
            Sync statistics
        """
        logger.info("Starting full price sync", hours=hours)
        
        gifts = await self.gift_service.gift_repo.get_all(limit=1000)
        
        total_created = 0
        total_errors = 0
        
        for gift in gifts:
            result = await self.sync_gift_prices(gift.id, hours=hours)
            total_created += result["created"]
            total_errors += result["errors"]
        
        logger.info(
            "Full price sync completed",
            total_created=total_created,
            total_errors=total_errors,
        )
        
        return {
            "created": total_created,
            "errors": total_errors,
            "total": total_created,
        }
