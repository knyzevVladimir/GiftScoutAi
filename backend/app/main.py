"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import alerts, analytics, gifts, users
from app.core.logging import get_logger, setup_logging
from app.core.settings import get_settings

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager.
    
    Handles startup and shutdown events for the FastAPI application.
    """
    settings = get_settings()
    
    # Startup
    logger.info("Starting GiftScoutAI application", environment=settings.app_env)
    setup_logging()
    
    yield
    
    # Shutdown
    logger.info("Shutting down GiftScoutAI application")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    settings = get_settings()
    
    app = FastAPI(
        title="GiftScoutAI API",
        description="AI-powered Telegram Gifts NFT market analytics",
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(gifts.router)
    app.include_router(analytics.router)
    app.include_router(users.router)
    app.include_router(alerts.router)
    
    # Health check endpoint
    @app.get("/health")
    async def health_check() -> dict:
        """Health check endpoint."""
        return {
            "status": "healthy",
            "app_name": settings.app_name,
            "app_env": settings.app_env,
            "version": "0.1.0",
        }
    
    return app


# Create application instance
app = create_app()
