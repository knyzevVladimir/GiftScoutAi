"""Telegram bot command handlers."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from app.core.logging import get_logger
from app.services.analytics_service import AnalyticsService
from app.services.alert_service import AlertService
from app.services.gift_service import GiftService
from app.services.user_service import UserService

logger = get_logger(__name__)
router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, user_service: UserService) -> None:
    """Handle /start command."""
    user = await user_service.get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
    )
    
    await message.answer(
        f"👋 Welcome to GiftScoutAI, {user.username or 'User'}!\n\n"
        "I help you track Telegram Gifts NFT prices and trends.\n\n"
        "📊 /trends - View trending gifts\n"
        "🔍 /search - Search for gifts\n"
        "⭐ /watchlist - Manage your watchlist\n"
        "🔔 /alerts - Manage price alerts\n"
        "📈 /stats - Market statistics\n"
        "ℹ️ /help - Show this help message",
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Handle /help command."""
    await message.answer(
        "📖 *GiftScoutAI Help*\n\n"
        "*Commands:*\n"
        "/start - Start the bot\n"
        "/help - Show this help\n"
        "/trends - View trending gifts\n"
        "/search - Search for gifts\n"
        "/watchlist - Manage your watchlist\n"
        "/alerts - Manage price alerts\n"
        "/stats - Market statistics\n\n"
        "*Features:*\n"
        "• Track gift prices in real-time\n"
        "• Set price alerts for your favorite gifts\n"
        "• View market trends and analytics\n"
        "• Manage your personal watchlist",
        parse_mode="Markdown",
    )


@router.message(Command("trends"))
async def cmd_trends(message: Message, analytics_service: AnalyticsService) -> None:
    """Handle /trends command."""
    try:
        trends = await analytics_service.get_trends(limit=5)
        
        if not trends:
            await message.answer("No trending gifts available right now.")
            return
        
        response = "📈 *Trending Gifts*\n\n"
        for trend in trends:
            emoji = "🚀" if trend.trend == "up" else "📉" if trend.trend == "down" else "➡️"
            change_text = f"+{trend.change_24h_pct:.2f}%" if trend.change_24h_pct and trend.change_24h_pct > 0 else f"{trend.change_24h_pct:.2f}%"
            
            response += (
                f"{emoji} *{trend.gift_name}*\n"
                f"   💰 {trend.price_ton:.2f} TON\n"
                f"   📊 {change_text} (24h)\n\n"
            )
        
        await message.answer(response, parse_mode="Markdown")
        
    except Exception as e:
        logger.error("Failed to fetch trends", error=str(e))
        await message.answer("Failed to fetch trends. Please try again later.")


@router.message(Command("stats"))
async def cmd_stats(message: Message, analytics_service: AnalyticsService) -> None:
    """Handle /stats command."""
    try:
        stats = await analytics_service.get_market_stats()
        
        response = (
            "📊 *Market Statistics*\n\n"
            f"🎁 Total Gifts: {stats.total_gifts}\n"
            f"💰 24h Volume: {stats.total_volume_24h:.2f} TON\n"
            f"📦 24h Sales: {stats.total_sales_24h}\n"
            f"💵 Avg Price: {stats.avg_price_ton:.2f} TON\n\n"
            "*Top Collections:*\n"
        )
        
        for collection in stats.top_collections[:5]:
            response += f"• {collection['name']}: {collection['count']} gifts\n"
        
        await message.answer(response, parse_mode="Markdown")
        
    except Exception as e:
        logger.error("Failed to fetch stats", error=str(e))
        await message.answer("Failed to fetch statistics. Please try again later.")


@router.message(Command("watchlist"))
async def cmd_watchlist(message: Message, user_service: UserService) -> None:
    """Handle /watchlist command."""
    try:
        user = await user_service.get_user_by_telegram_id(message.from_user.id)
        if not user:
            await message.answer("Please start the bot first with /start")
            return
        
        watchlist = await user_service.get_watchlist(user.id)
        
        if not watchlist:
            await message.answer(
                "⭐ *Your Watchlist*\n\n"
                "Your watchlist is empty.\n\n"
                "Use /search to find gifts and add them to your watchlist.",
                parse_mode="Markdown",
            )
            return
        
        response = "⭐ *Your Watchlist*\n\n"
        # In a real implementation, we would fetch gift details
        response += f"You have {len(watchlist)} gifts in your watchlist.\n\n"
        response += "Use /search to view gift details."
        
        await message.answer(response, parse_mode="Markdown")
        
    except Exception as e:
        logger.error("Failed to fetch watchlist", error=str(e))
        await message.answer("Failed to fetch watchlist. Please try again later.")


@router.message(Command("alerts"))
async def cmd_alerts(message: Message, alert_service: AlertService, user_service: UserService) -> None:
    """Handle /alerts command."""
    try:
        user = await user_service.get_user_by_telegram_id(message.from_user.id)
        if not user:
            await message.answer("Please start the bot first with /start")
            return
        
        alerts = await alert_service.get_user_alerts(user.id, sent=False)
        
        if not alerts:
            await message.answer(
                "🔔 *Your Alerts*\n\n"
                "You have no active alerts.\n\n"
                "Use /search to find gifts and set price alerts.",
                parse_mode="Markdown",
            )
            return
        
        response = f"🔔 *Your Alerts* ({len(alerts)} active)\n\n"
        # In a real implementation, we would fetch gift details
        response += "You have active price alerts set.\n\n"
        response += "Use /search to view gift details and manage alerts."
        
        await message.answer(response, parse_mode="Markdown")
        
    except Exception as e:
        logger.error("Failed to fetch alerts", error=str(e))
        await message.answer("Failed to fetch alerts. Please try again later.")


@router.message(Command("search"))
async def cmd_search(message: Message) -> None:
    """Handle /search command."""
    await message.answer(
        "🔍 *Search Gifts*\n\n"
        "To search for gifts, please provide a search term.\n"
        "Example: /search rare\n\n"
        "Or use the interactive search feature (coming soon).",
        parse_mode="Markdown",
    )
