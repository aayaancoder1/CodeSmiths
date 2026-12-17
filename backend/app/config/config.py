import os
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore",
        secrets_dir="/run/secrets" if Path("/run/secrets").is_dir() else None,
    )

    # General
    APP_NAME: str = "AI Company Brain Backend"
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    @property
    def PROJECT_NAME(self) -> str:
        """Alias for APP_NAME kept for forward compatibility."""
        return self.APP_NAME


    # Security
    SECRET_KEY: str = Field(
        default="SUPER_SECRET_CHANGE_ME_IN_PRODUCTION_1234567890",
        description="Key used for JWT token signing"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60, ge=5, le=1440)
    FRONTEND_ORIGIN: str = "http://127.0.0.1:43179"

    @model_validator(mode="after")
    def reject_production_defaults(self):
        origin = urlsplit(self.FRONTEND_ORIGIN)
        if self.ENVIRONMENT == "production" and (
            self.SECRET_KEY == "SUPER_SECRET_CHANGE_ME_IN_PRODUCTION_1234567890"
            or len(self.SECRET_KEY) < 32
            or self.POSTGRES_PASSWORD == "postgres"
            or self.DEBUG
            or origin.scheme != "https"
            or not origin.hostname
            or origin.hostname in {"localhost", "127.0.0.1", "::1"}
            or origin.username is not None
            or origin.password is not None
            or origin.path
            or origin.query
            or origin.fragment
        ):
            raise ValueError("Production requires strong credentials, DEBUG=false, and a public HTTPS FRONTEND_ORIGIN")
        return self

    # Database
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "brain_db"
    
    @property
    def DATABASE_URL(self) -> str:
        # Asyncpg postgres url
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def SYNC_DATABASE_URL(self) -> str:
        # Sync postgres url for alembic/migrations
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Redis & Eventing
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None

    @property
    def REDIS_URL(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # Celery
    CELERY_BROKER_URL: str | None = None
    CELERY_RESULT_BACKEND: str | None = None

    @property
    def BROKER_URL(self) -> str:
        return self.CELERY_BROKER_URL or self.REDIS_URL

    @property
    def RESULT_BACKEND(self) -> str:
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL

    # Storage
    STORAGE_DIR: str = str(Path(__file__).resolve().parents[2] / "storage")
    QDRANT_URL: str = "http://127.0.0.1:6333"
    EMBEDDING_CACHE_DIR: str | None = None
    NEO4J_URI: str = "bolt://127.0.0.1:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str | None = None

    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 100

    # Logging
    LOG_LEVEL: str = "INFO"


settings = Settings()
