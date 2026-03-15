"""
app/core/config.py
------------------
Centralised application settings loaded from the .env file.
Uses pydantic-settings for type-safe env var parsing and caching.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Database ---
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/omniscraper"

    # --- SerpApi ---
    SERPAPI_KEY: str = "YOUR_SERPAPI_KEY"

    # --- Google Custom Search ---
    GOOGLE_API_KEY: str = "YOUR_GOOGLE_API_KEY"
    GOOGLE_CSE_ID: str = "YOUR_GOOGLE_CSE_ID"

    # --- YouTube Data API ---
    YOUTUBE_API_KEY: str = "YOUR_YOUTUBE_API_KEY"

    # --- App Security ---
    SECRET_KEY: str = "YOUR_SECRET_KEY_HERE"

    # --- CORS ---
    # Stored as a plain comma-separated string so pydantic-settings does not
    # attempt JSON-decoding it. Use the `allowed_origins` property for a list.
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def allowed_origins(self) -> List[str]:
        """Return ALLOWED_ORIGINS as a list, split on commas."""
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings singleton to avoid re-parsing .env on every call."""
    return Settings()
