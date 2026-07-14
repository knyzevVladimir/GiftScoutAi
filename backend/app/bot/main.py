"""Telegram bot main application."""

import asyncio

from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.bot_service import TelegramBotService
from app.bot.handlers import router as handlers_router
from app.core.logging import get_logger, setup_logging
from app.core.settings import get_settings
from app.db.session import init_db, close_db
from app.repositories.alert_repository import AlertRepository
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.repositories.user_repository import UserRepository
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.gift_service import GiftService
from app.services.user_service import UserService

logger = get_logger(__name__)


async def main() -> None:
    """Main bot application entry point."""
    setup_logging()
    settings = get_settings()
    
    logger.info("Starting Telegram bot", environment=settings.app_env)
    
    # Initialize database
    await init_db()
    
    try:
        # Initialize repositories
        async with get_db() as session:
            gift_repo = GiftRepository(session)
            price_repo = PriceRepository(session)
            user_repo = UserRepository(session)
            alert_repo = AlertRepository(session)
            
            # Initialize services
            gift_service = GiftService(gift_repo, price_repo)
            analytics_service = AnalyticsService(gift_repo, price_repo)
            user_service = UserService(user_repo)
            alert_service = AlertService(alert_repo, price_repo)
            
            # Initialize bot service
            bot_service = TelegramBotService(
                user_service=user_service,
                gift_service=gift_service,
                analytics_service=analytics_service,
                alert_service=alert_service,
            )
            
            # Setup dispatcher
            dp = Dispatcher(storage=MemoryStorage())
            dp.include_router(handlers_router)
            
            # Set bot instance for handlers
            dp["bot_service"] = bot_service
            dp["user_service"] = user_service
            dp["gift_service"] = gift_service
            dp["analytics_service"] = analytics_service
            dp["alert_service"] = alert_service
            
            # Start polling
            logger.info("Bot polling started")
            await dp.start_polling(bot_service.bot)
            
    except asyncio.CancelledError:
        logger.info("Bot polling cancelled")
    except Exception as e:
        logger.error("Bot fatal error", error=str(e))
    finally:
        await close_db()
        logger.info("Telegram bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
