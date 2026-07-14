"""Background worker for periodic sync jobs."""

import asyncio

from app.core.logging import get_logger, setup_logging
from app.core.settings import get_settings
from app.db.session import init_db, close_db
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.services.external_api import GiftAssetAPIClient
from app.services.gift_service import GiftService
from app.services.gift_sync import GiftSyncService

logger = get_logger(__name__)


async def sync_worker() -> None:
    """Background worker for periodic sync jobs."""
    setup_logging()
    settings = get_settings()
    
    logger.info("Starting sync worker", environment=settings.app_env)
    
    # Initialize database
    await init_db()
    
    try:
        # Initialize services
        api_client = GiftAssetAPIClient()
        
        async with get_db() as session:
            gift_repo = GiftRepository(session)
            price_repo = PriceRepository(session)
            
            gift_service = GiftService(gift_repo, price_repo)
            sync_service = GiftSyncService(gift_service, price_repo, api_client)
            
            # Sync interval in seconds
            gift_sync_interval = 3600  # 1 hour
            price_sync_interval = 300  # 5 minutes
            
            logger.info(
                "Sync worker ready",
                gift_sync_interval=gift_sync_interval,
                price_sync_interval=price_sync_interval,
            )
            
            # Main loop
            while True:
                try:
                    # Sync gifts (less frequent)
                    logger.info("Running gift sync")
                    gift_result = await sync_service.sync_all_gifts(limit=1000)
                    logger.info(
                        "Gift sync completed",
                        created=gift_result["created"],
                        updated=gift_result["updated"],
                        errors=gift_result["errors"],
                    )
                    
                    # Sync prices (more frequent)
                    logger.info("Running price sync")
                    price_result = await sync_service.sync_all_prices(hours=24)
                    logger.info(
                        "Price sync completed",
                        created=price_result["created"],
                        errors=price_result["errors"],
                    )
                    
                    # Wait before next sync cycle
                    await asyncio.sleep(price_sync_interval)
                    
                except Exception as e:
                    logger.error("Sync worker error", error=str(e))
                    await asyncio.sleep(60)  # Wait 1 minute on error
                    
    except asyncio.CancelledError:
        logger.info("Sync worker cancelled")
    except Exception as e:
        logger.error("Sync worker fatal error", error=str(e))
    finally:
        await close_db()
        logger.info("Sync worker stopped")


if __name__ == "__main__":
    asyncio.run(sync_worker())
