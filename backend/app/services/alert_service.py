"""Alert service for alert management."""

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.repositories.alert_repository import AlertRepository
from app.repositories.price_repository import PriceRepository
from app.schemas.alert import AlertCreate


class AlertService:
    """Service for alert business logic."""
    
    def __init__(
        self,
        alert_repo: AlertRepository,
        price_repo: PriceRepository,
    ) -> None:
        """Initialize alert service.
        
        Args:
            alert_repo: Alert repository
            price_repo: Price repository
        """
        self.alert_repo = alert_repo
        self.price_repo = price_repo
    
    async def create_alert(self, alert_create: AlertCreate) -> Alert:
        """Create a new price alert.
        
        Args:
            alert_create: Alert creation data
            
        Returns:
            Created alert
        """
        return await self.alert_repo.create_alert(
            user_id=alert_create.user_id,
            gift_id=alert_create.gift_id,
            trigger_price=float(alert_create.trigger_price),
        )
    
    async def get_user_alerts(
        self,
        user_id: int,
        sent: bool | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Alert]:
        """Get alerts for a user.
        
        Args:
            user_id: User ID
            sent: Filter by sent status
            offset: Pagination offset
            limit: Pagination limit
            
        Returns:
            List of alerts
        """
        return await self.alert_repo.get_user_alerts(
            user_id=user_id,
            sent=sent,
            offset=offset,
            limit=limit,
        )
    
    async def get_pending_alerts(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Alert]:
        """Get all pending alerts.
        
        Args:
            offset: Pagination offset
            limit: Pagination limit
            
        Returns:
            List of pending alerts
        """
        return await self.alert_repo.get_pending_alerts(
            offset=offset,
            limit=limit,
        )
    
    async def check_and_trigger_alerts(self) -> list[Alert]:
        """Check all pending alerts and trigger those that meet conditions.
        
        Returns:
            List of triggered alerts
        """
        pending_alerts = await self.alert_repo.get_pending_alerts(limit=1000)
        triggered = []
        
        for alert in pending_alerts:
            latest_price = await self.price_repo.get_latest_price(alert.gift_id)
            if not latest_price or not latest_price.price_ton:
                continue
            
            # Check if price meets trigger condition
            if latest_price.price_ton >= alert.trigger_price:
                await self.alert_repo.mark_as_sent(alert.id)
                triggered.append(alert)
        
        return triggered
    
    async def delete_alert(self, user_id: int, alert_id: int) -> bool:
        """Delete an alert for a user.
        
        Args:
            user_id: User ID
            alert_id: Alert ID
            
        Returns:
            True if deleted, False otherwise
        """
        return await self.alert_repo.delete_user_alert(user_id, alert_id)
    
    async def get_alerts_for_gift(
        self,
        gift_id: int,
        current_price: Decimal,
    ) -> list[Alert]:
        """Get alerts that should trigger for a given price.
        
        Args:
            gift_id: Gift ID
            current_price: Current price
            
        Returns:
            List of alerts to trigger
        """
        return await self.alert_repo.check_alert_for_price(gift_id, current_price)
