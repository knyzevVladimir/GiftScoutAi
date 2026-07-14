"""API routes."""

from app.api.routes.alerts import router as alerts_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.gifts import router as gifts_router
from app.api.routes.users import router as users_router

__all__ = ["alerts_router", "analytics_router", "gifts_router", "users_router"]
