"""Alert repository for alert operations."""

from datetime import datetime

from decimal import Decimal

from sqlalchemy import Select, select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.repositories.base import BaseRepository


class AlertRepository(BaseRepository[Alert]):
    """Repository for alert operations."""
    
    def __init__(self, session: AsyncSession) -> None:
        """Initialize alert repository.
        
        Args:
            session: Async database session
        """
        super().__init__(Alert, session)
    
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
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of alerts
        """
        stmt = select(Alert).where(Alert.user_id == user_id)
        
        if sent is not None:
            stmt = stmt.where(Alert.sent == sent)
        
        stmt = stmt.order_by(desc(Alert.created_at)).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_gift_alerts(
        self,
        gift_id: int,
        sent: bool | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Alert]:
        """Get alerts for a gift.
        
        Args:
            gift_id: Gift ID
            sent: Filter by sent status
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of alerts
        """
        stmt = select(Alert).where(Alert.gift_id == gift_id)
        
        if sent is not None:
            stmt = stmt.where(Alert.sent == sent)
        
        stmt = stmt.order_by(desc(Alert.created_at)).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_pending_alerts(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Alert]:
        """Get all pending (not sent) alerts.
        
        Args:
            offset: Offset for pagination
            limit: Limit for pagination
            
        Returns:
            List of pending alerts
        """
        stmt = (
            select(Alert)
            .where(Alert.sent == False)
            .order_by(desc(Alert.created_at))
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def create_alert(
        self,
        user_id: int,
        gift_id: int,
        trigger_price: float,
    ) -> Alert:
        """Create a new alert.
        
        Args:
            user_id: User ID
            gift_id: Gift ID
            trigger_price: Price threshold
            
        Returns:
            Created alert
        """
        alert = Alert(
            user_id=user_id,
            gift_id=gift_id,
            trigger_price=Decimal(str(trigger_price)),
            sent=False,
        )
        return await self.create(alert)
    
    async def mark_as_sent(self, alert_id: int) -> Alert:
        """Mark alert as sent.
        
        Args:
            alert_id: Alert ID
            
        Returns:
            Updated alert
        """
        alert = await self.get(alert_id)
        if not alert:
            raise ValueError(f"Alert {alert_id} not found")
        
        alert.sent = True
        alert.triggered_at = datetime.utcnow()
        return await self.update(alert)
    
    async def check_alert_for_price(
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
        stmt = (
            select(Alert)
            .where(
                and_(
                    Alert.gift_id == gift_id,
                    Alert.sent == False,
                    Alert.trigger_price >= current_price,
                )
            )
            .order_by(desc(Alert.created_at))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def delete_user_alert(self, user_id: int, alert_id: int) -> bool:
        """Delete an alert for a user.
        
        Args:
            user_id: User ID
            alert_id: Alert ID
            
        Returns:
            True if deleted, False otherwise
        """
        alert = await self.get(alert_id)
        if not alert or alert.user_id != user_id:
            return False
        
        return await self.delete(alert_id)
