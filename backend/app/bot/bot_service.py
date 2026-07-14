"""Telegram bot service for user interactions."""

from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.types import Message

from app.core.logging import get_logger
from app.core.settings import get_settings
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.gift_service import GiftService
from app.services.user_service import UserService

logger = get_logger(__name__)


class TelegramBotService:
    """Service for Telegram bot operations."""
    
    def __init__(
        self,
        user_service: UserService,
        gift_service: GiftService,
        analytics_service: AnalyticsService,
        alert_service: AlertService,
    ) -> None:
        """Initialize Telegram bot service.
        
        Args:
            user_service: User service
            gift_service: Gift service
            analytics_service: Analytics service
            alert_service: Alert service
        """
        settings = get_settings()
        self.bot = Bot(token=settings.telegram_bot_token, parse_mode=ParseMode.MARKDOWN)
        self.user_service = user_service
        self.gift_service = gift_service
        self.analytics_service = analytics_service
        self.alert_service = alert_service
    
    async def send_alert_notification(
        self,
        telegram_id: int,
        gift_name: str,
        current_price: float,
        trigger_price: float,
    ) -> bool:
        """Send price alert notification to user.
        
        Args:
            telegram_id: User's Telegram ID
            gift_name: Name of the gift
            current_price: Current price
            trigger_price: Trigger price
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            message = (
                f"🔔 *Price Alert Triggered!*\n\n"
                f"🎁 *{gift_name}*\n"
                f"💰 Current Price: {current_price:.2f} TON\n"
                f"🎯 Trigger Price: {trigger_price:.2f} TON\n\n"
                f"The price has reached your alert threshold!"
            )
            
            await self.bot.send_message(
                chat_id=telegram_id,
                text=message,
                parse_mode=ParseMode.MARKDOWN,
            )
            
            logger.info(
                "Alert notification sent",
                telegram_id=telegram_id,
                gift_name=gift_name,
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to send alert notification",
                telegram_id=telegram_id,
                error=str(e),
            )
            return False
    
    async def send_watchlist_update(
        self,
        telegram_id: int,
        gift_name: str,
        action: str,
    ) -> bool:
        """Send watchlist update notification.
        
        Args:
            telegram_id: User's Telegram ID
            gift_name: Name of the gift
            action: Action performed (add/remove)
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            emoji = "➕" if action == "add" else "➖"
            message = (
                f"{emoji} *Watchlist Updated*\n\n"
                f"🎁 *{gift_name}*\n"
                f"{'Added to' if action == 'add' else 'Removed from'} your watchlist."
            )
            
            await self.bot.send_message(
                chat_id=telegram_id,
                text=message,
                parse_mode=ParseMode.MARKDOWN,
            )
            
            logger.info(
                "Watchlist update sent",
                telegram_id=telegram_id,
                gift_name=gift_name,
                action=action,
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to send watchlist update",
                telegram_id=telegram_id,
                error=str(e),
            )
            return False
    
    async def send_market_summary(
        self,
        telegram_id: int,
    ) -> bool:
        """Send daily market summary to user.
        
        Args:
            telegram_id: User's Telegram ID
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            stats = await self.analytics_service.get_market_stats()
            trends = await self.analytics_service.get_trends(limit=3)
            
            message = (
                f"📊 *Daily Market Summary*\n\n"
                f"🎁 Total Gifts: {stats.total_gifts}\n"
                f"💰 24h Volume: {stats.total_volume_24h:.2f} TON\n"
                f"📦 24h Sales: {stats.total_sales_24h}\n"
                f"💵 Avg Price: {stats.avg_price_ton:.2f} TON\n\n"
                f"*Top Trending:*\n"
            )
            
            for trend in trends:
                emoji = "🚀" if trend.trend == "up" else "📉" if trend.trend == "down" else "➡️"
                change_text = f"+{trend.change_24h_pct:.2f}%" if trend.change_24h_pct and trend.change_24h_pct > 0 else f"{trend.change_24h_pct:.2f}%"
                message += f"{emoji} {trend.gift_name}: {trend.price_ton:.2f} TON ({change_text})\n"
            
            await self.bot.send_message(
                chat_id=telegram_id,
                text=message,
                parse_mode=ParseMode.MARKDOWN,
            )
            
            logger.info("Market summary sent", telegram_id=telegram_id)
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to send market summary",
                telegram_id=telegram_id,
                error=str(e),
            )
            return False
    
    async def broadcast_message(
        self,
        message: str,
        user_ids: list[int] | None = None,
    ) -> dict:
        """Broadcast message to users.
        
        Args:
            message: Message to broadcast
            user_ids: Specific user IDs to send to (None for all users)
            
        Returns:
            Dictionary with success/failure counts
        """
        success = 0
        failure = 0
        
        if user_ids is None:
            # Get all users
            users = await self.user_service.user_repo.get_all(limit=10000)
            user_ids = [user.telegram_id for user in users]
        
        for telegram_id in user_ids:
            try:
                await self.bot.send_message(
                    chat_id=telegram_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN,
                )
                success += 1
            except Exception as e:
                logger.error(
                    "Failed to send broadcast message",
                    telegram_id=telegram_id,
                    error=str(e),
                )
                failure += 1
        
        logger.info(
            "Broadcast completed",
            success=success,
            failure=failure,
        )
        
        return {"success": success, "failure": failure}
