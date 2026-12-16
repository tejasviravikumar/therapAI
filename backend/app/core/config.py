from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Empath API"
    api_prefix: str = "/api/v1"
    database_url: str = ""
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    model_artifact_dir: str = "artifacts/emotion"
    emotion_uncertainty_threshold: float = 0.42
    max_message_chars: int = 12000
    context_ttl_seconds: int = 1800
    frontend_url: str = "http://localhost:8443"
    frontend_origins: str = "http://localhost:8443,http://127.0.0.1:8443,http://localhost:5173,http://127.0.0.1:5173"

    @field_validator("database_url")
    @classmethod
    def require_postgres(cls, value: str) -> str:
        if not value.startswith(("postgresql://", "postgresql+psycopg://")):
            raise ValueError("DATABASE_URL must point to PostgreSQL")
        return value

    @field_validator("jwt_secret_key")
    @classmethod
    def require_secret(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("JWT_SECRET_KEY must be set to at least 32 characters")
        return value

    @property
    def cors_origins(self) -> list[str]:
        origins = [item.strip() for item in self.frontend_origins.split(",") if item.strip()]
        if self.frontend_url not in origins:
            origins.append(self.frontend_url)
        return origins


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

