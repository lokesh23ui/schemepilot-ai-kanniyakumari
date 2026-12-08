from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SchemePilot AI API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEMO_MODE: bool = True

    DATABASE_URL: str = "sqlite:///./schemepilot.db"
    DIRECT_DATABASE_URL: str = ""

    JWT_SECRET: str = "schemepilot-dev-secret-change-in-production-32chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 720

    FRONTEND_ORIGIN: str = "http://localhost:5173"
    ALLOWED_ORIGINS: str = ""

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"

    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024  # 10 MB

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.strip().lower() == "production"

    @property
    def normalized_database_url(self) -> str:
        url = self.DATABASE_URL.strip()
        if url.startswith("postgres://"):
            url = "postgresql+psycopg://" + url[len("postgres://"):]
        elif url.startswith("postgresql://") and "+psycopg" not in url:
            url = "postgresql+psycopg://" + url[len("postgresql://"):]
        return url

    @property
    def normalized_direct_database_url(self) -> str:
        raw = self.DIRECT_DATABASE_URL.strip() or self.DATABASE_URL.strip()
        if raw.startswith("postgres://"):
            raw = "postgresql+psycopg://" + raw[len("postgres://"):]
        elif raw.startswith("postgresql://") and "+psycopg" not in raw:
            raw = "postgresql+psycopg://" + raw[len("postgresql://"):]
        return raw

    @property
    def cors_origins(self) -> List[str]:
        origins: List[str] = []
        if not self.is_production:
            origins.extend([
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:4173",
            ])

        for raw_list in (self.FRONTEND_ORIGIN, self.ALLOWED_ORIGINS):
            if not raw_list:
                continue
            for item in raw_list.split(","):
                cleaned = item.strip().rstrip("/")
                if not cleaned:
                    continue
                if self.is_production and cleaned == "*":
                    # Never allow wildcard CORS origins in production
                    continue
                if cleaned not in origins:
                    origins.append(cleaned)
        return origins

    @property
    def ai_live_enabled(self) -> bool:
        return bool(self.GEMINI_API_KEY and self.GEMINI_API_KEY.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
