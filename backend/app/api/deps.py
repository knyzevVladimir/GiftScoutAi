"""API dependencies for FastAPI routes."""

from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.alert_repository import AlertRepository
from app.repositories.gift_repository import GiftRepository
from app.repositories.price_repository import PriceRepository
from app.repositories.user_repository import UserRepository
from app.services.alert_service import AlertService
from app.services.analytics_service import AnalyticsService
from app.services.gift_service import GiftService
from app.services.user_service import UserService


async def get_gift_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[GiftRepository, None]:
    """Get gift repository instance.
    
    Args:
        session: Database session
        
    Yields:
        GiftRepository instance
    """
    yield GiftRepository(session)


async def get_price_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[PriceRepository, None]:
    """Get price repository instance.
    
    Args:
        session: Database session
        
    Yields:
        PriceRepository instance
    """
    yield PriceRepository(session)


async def get_user_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[UserRepository, None]:
    """Get user repository instance.
    
    Args:
        session: Database session
        
    Yields:
        UserRepository instance
    """
    yield UserRepository(session)


async def get_alert_repository(
    session: AsyncSession = Depends(get_db),
) -> AsyncGenerator[AlertRepository, None]:
    """Get alert repository instance.
    
    Args:
        session: Database session
        
    Yields:
        AlertRepository instance
    """
    yield AlertRepository(session)


async def get_gift_service(
    gift_repo: GiftRepository = Depends(get_gift_repository),
    price_repo: PriceRepository = Depends(get_price_repository),
) -> AsyncGenerator[GiftService, None]:
    """Get gift service instance.
    
    Args:
        gift_repo: Gift repository
        price_repo: Price repository
        
    Yields:
        GiftService instance
    """
    yield GiftService(gift_repo, price_repo)


async def get_analytics_service(
    gift_repo: GiftRepository = Depends(get_gift_repository),
    price_repo: PriceRepository = Depends(get_price_repository),
) -> AsyncGenerator[AnalyticsService, None]:
    """Get analytics service instance.
    
    Args:
        gift_repo: Gift repository
        price_repo: Price repository
        
    Yields:
        AnalyticsService instance
    """
    yield AnalyticsService(gift_repo, price_repo)


async def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
) -> AsyncGenerator[UserService, None]:
    """Get user service instance.
    
    Args:
        user_repo: User repository
        
    Yields:
        UserService instance
    """
    yield UserService(user_repo)


async def get_alert_service(
    alert_repo: AlertRepository = Depends(get_alert_repository),
    price_repo: PriceRepository = Depends(get_price_repository),
) -> AsyncGenerator[AlertService, None]:
    """Get alert service instance.
    
    Args:
        alert_repo: Alert repository
        price_repo: Price repository
        
    Yields:
        AlertService instance
    """
    yield AlertService(alert_repo, price_repo)
