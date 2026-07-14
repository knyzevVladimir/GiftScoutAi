"""User repository for user operations."""

from typing import Optional

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for user operations."""
    
    def __init__(self, session: AsyncSession) -> None:
        """Initialize user repository.
        
        Args:
            session: Async database session
        """
        super().__init__(User, session)
    
    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID.
        
        Args:
            telegram_id: Telegram user ID
            
        Returns:
            User or None
        """
        return await self.get_by_field("telegram_id", telegram_id)
    
    async def get_or_create_by_telegram_id(
        self,
        telegram_id: int,
        username: str | None = None,
    ) -> User:
        """Get existing user or create new one.
        
        Args:
            telegram_id: Telegram user ID
            username: Telegram username
            
        Returns:
            User instance
        """
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            return user
        
        user = User(
            telegram_id=telegram_id,
            username=username,
            watchlist=[],
        )
        return await self.create(user)
    
    async def add_to_watchlist(self, user_id: int, gift_id: int) -> User:
        """Add gift to user's watchlist.
        
        Args:
            user_id: User ID
            gift_id: Gift ID
            
        Returns:
            Updated user
        """
        user = await self.get(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        if gift_id not in user.watchlist:
            user.watchlist.append(gift_id)
        
        return await self.update(user)
    
    async def remove_from_watchlist(self, user_id: int, gift_id: int) -> User:
        """Remove gift from user's watchlist.
        
        Args:
            user_id: User ID
            gift_id: Gift ID
            
        Returns:
            Updated user
        """
        user = await self.get(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        if gift_id in user.watchlist:
            user.watchlist.remove(gift_id)
        
        return await self.update(user)
    
    async def update_notification_threshold(
        self,
        user_id: int,
        threshold: float,
    ) -> User:
        """Update user's notification threshold.
        
        Args:
            user_id: User ID
            threshold: New threshold value
            
        Returns:
            Updated user
        """
        user = await self.get(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        from decimal import Decimal
        user.notification_threshold = Decimal(str(threshold))
        return await self.update(user)
    
    async def update_username(self, user_id: int, username: str) -> User:
        """Update user's username.
        
        Args:
            user_id: User ID
            username: New username
            
        Returns:
            Updated user
        """
        user = await self.get(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        user.username = username
        return await self.update(user)
