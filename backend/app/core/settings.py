"""Application configuration using Pydantic v2 Settings."""

from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "GiftScoutAI"
    app_env: str = Field(default="development", pattern="^(development|staging|production)$")
    debug: bool = False
    log_level: str = "INFO"
    secret_key: str = Field(default="development-secret-key-change-in-production", min_length=32)

    # Database
    database_url: str = Field(default="postgresql+asyncpg://giftscout:password@localhost:5432/giftscoutai", description="PostgreSQL connection string")
    db_pool_size: int = Field(default=20, ge=5, le=100)
    db_max_overflow: int = Field(default=10, ge=0, le=50)

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = Field(default=900, description="Cache TTL in seconds")

    # External APIs
    giftasset_api_key: str = Field(default="dev-api-key", description="Gift Asset API key")
    giftasset_base_url: str = "https://giftasset.gifts/api/v1"
    openrouter_api_key: str = Field(default="dev-api-key", description="OpenRouter API key")

    # Telegram Bot
    telegram_bot_token: str = Field(default="dev-bot-token", description="Telegram bot token from @BotFather")
    telegram_webhook_url: str | None = None

    # AI Configuration
    ai_model: str = "deepseek/deepseek-chat"
    ai_temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    ai_max_tokens: int = Field(default=500, ge=100, le=4000)
    ai_cache_ttl: int = 900

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Allowed CORS origins",
    )

    # Rate Limiting
    rate_limit_anonymous: int = Field(default=10, description="Requests per minute")
    rate_limit_authenticated: int = 100
    rate_limit_premium: int = 500

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"


# Global settings instance - will be loaded on first access
# Use get_settings() function to access settings
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance, loading from environment if needed."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


# For backward compatibility, provide a property that loads on access
class SettingsProxy:
    """Lazy-loading proxy for settings."""
    
    def __getattr__(self, name: str) -> Any:
        return getattr(get_settings(), name)


settings = SettingsProxy()
