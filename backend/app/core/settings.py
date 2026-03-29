from __future__ import annotations

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    ENVIRONMENT: str = Field(default="development")
    DEBUG: bool = Field(default=False)
    API_PREFIX: str = Field(default="/api")

    APP_NAME: str = Field(default="archisider-api")
    APP_VERSION: str = Field(default="0.1.0")
    APP_DESCRIPTION: str = Field(default="Archisider backend API")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://archisider:archisider@localhost:5432/archisider"
    )
    DATABASE_POOL_SIZE: int = Field(default=5)
    DATABASE_MAX_OVERFLOW: int = Field(default=10)

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""

    @computed_field  # type: ignore[prop-decorator]
    @property
    def redis_url(self) -> str:
        """Get Redis URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # Auth/JWT
    JWT_ISSUER: str = Field(default="archisider")
    JWT_AUDIENCE: str = Field(default="archisider-web")
    JWT_ACCESS_TTL_SECONDS: int = Field(default=15 * 60)
    JWT_SIGNING_KEY: str = Field(default="dev-only-change-me-please-change-this-key")

    # Pagination
    DEFAULT_PAGE_SIZE: int = Field(default=20)
    MAX_PAGE_SIZE: int = Field(default=100)

    # Request Limits
    RATE_LIMIT_ENABLED: bool = Field(default=True)

    # Logging
    LOG_INCLUDE_REQUEST_ID: bool = Field(default=True)
    LOG_SHOW_CALLER: bool = Field(default=False)
    LOG_FORMAT: str = Field(default="console")
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FILE_ENABLED: bool = Field(default=False)
    LOG_FILE_PATH: str = Field(default="")

    # Security/HTTP
    HSTS_MAX_AGE: int = Field(default=31_536_000)
    HTTPS_ONLY: bool = Field(default=False)
    TESTING: bool = Field(default=False)

    CORS_ORIGINS: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True)
    CORS_ALLOW_METHODS: list[str] = Field(default_factory=lambda: ["*"])
    CORS_ALLOW_HEADERS: list[str] = Field(default_factory=lambda: ["*"])

    MAX_FORM_BODY_SIZE: int = Field(default=10 * 1024 * 1024)
    MAX_REQUEST_BODY_SIZE: int = Field(default=10 * 1024 * 1024)

    # Email/SMTP
    SMTP_HOST: str = Field(default="localhost")
    SMTP_PORT: int = Field(default=1025)
    SMTP_USERNAME: str | None = Field(default=None)
    SMTP_PASSWORD: str | None = Field(default=None)
    SMTP_FROM: str = Field(default="noreply@example.com")

    # LLM
    OPENAI_API_KEY: str | None = Field(default=None)
    OPENAI_MODEL: str = Field(default="gpt-5")


settings = Settings()
