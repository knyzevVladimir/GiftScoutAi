"""User service for user operations."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    """Service for user business logic."""
    
    def __init__(self, user_repo: UserRepository) -> None:
        """Initialize user service.
        
        Args:
            user_repo: User repository
        """
        self.user_repo = user_repo
    
    async def get_user(self, user_id: int) -> User | None:
        """Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User or None
        """
        return await self.user_repo.get(user_id)
    
    async def get_user_by_telegram_id(self, telegram_id: int) -> User | None:
        """Get user by Telegram ID.
        
        Args:
            telegram_id: Telegram user ID
            
        Returns:
            User or None
        """
        return await self.user_repo.get_by_telegram_id(telegram_id)
    
    async def get_or_create_user(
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
        return await self.user_repo.get_or_create_by_telegram_id(
            telegram_id=telegram_id,
            username=username,
        )
    
    async def update_user(self, user_id: int, user_update: UserUpdate) -> User | None:
        """Update user profile.
        
        Args:
            user_id: User ID
            user_update: User update data
            
        Returns:
            Updated user or None
        """
        user = await self.user_repo.get(user_id)
        if not user:
            return None
        
        if user_update.username is not None:
            user = await self.user_repo.update_username(user_id, user_update.username)
        
        if user_update.notification_threshold is not None:
            user = await self.user_repo.update_notification_threshold(
                user_id,
                float(user_update.notification_threshold),
            )
        
        return user
    
    async def add_to_watchlist(self, user_id: int, gift_id: int) -> User:
        """Add gift to user's watchlist.
        
        Args:
            user_id: User ID
            gift_id: Gift ID
            
        Returns:
            Updated user
        """
        return await self.user_repo.add_to_watchlist(user_id, gift_id)
    
    async def remove_from_watchlist(self, user_id: int, gift_id: int) -> User:
        """Remove gift from user's watchlist.
        
        Args:
            user_id: User ID
            gift_id: Gift ID
            
        Returns:
            Updated user
        """
        return await self.user_repo.remove_from_watchlist(user_id, gift_id)
    
    async def get_watchlist(self, user_id: int) -> list[int]:
        """Get user's watchlist.
        
        Args:
            user_id: User ID
            
        Returns:
            List of gift IDs
        """
        user = await self.user_repo.get(user_id)
        if not user:
            return []
        
        return user.watchlist
