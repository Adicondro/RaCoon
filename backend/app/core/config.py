"""
Application configuration loaded from environment variables / .env file.
All settings are validated by Pydantic at startup.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "RaCoon"
    app_version: str = "0.1.0"
    app_env: str = "development"
    debug: bool = True

    database_url: str = "sqlite+aiosqlite:///./racoon.db"

    binance_base_url: str = "https://api.binance.com"

    scheduler_interval_seconds: int = 60


# Single shared instance — import this everywhere
settings = Settings()
