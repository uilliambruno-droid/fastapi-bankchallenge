from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = BASE_DIR / "bank.db"
DEFAULT_JWT_SECRET = "change-me-in-production-with-at-least-32-chars"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = f"sqlite+aiosqlite:///{DEFAULT_DB_PATH}"
    jwt_secret_key: str = DEFAULT_JWT_SECRET
    jwt_secret_key_fallbacks: list[str] = []
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "fastapi-bankchallenge"
    jwt_audience: str = "fastapi-bankchallenge-api"
    access_token_expire_minutes: int = 60
    refresh_token_expire_minutes: int = 60 * 24 * 7
    cors_origins: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080",
    ]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.app_env == "production" and settings.jwt_secret_key == DEFAULT_JWT_SECRET:
        raise RuntimeError("JWT_SECRET_KEY must be set to a secure value in production")
    return settings


settings = get_settings()
