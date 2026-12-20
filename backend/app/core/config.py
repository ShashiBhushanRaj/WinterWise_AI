
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "WINTERWISE"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    weather_daily_request_budget: int = 5000

    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000

    FRONTEND_ORIGINS: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173"
    )

    ALLOWED_HOSTS: str = "localhost,127.0.0.1"

    LOG_LEVEL: str = "INFO"

    # Future secrets: backend only.
    JWT_SECRET_KEY: str = Field(default="")
    OPEN_METEO_API_KEY: str = Field(default="")
    NEO4J_URI: str = Field(default="")
    NEO4J_USERNAME: str = Field(default="")
    NEO4J_PASSWORD: str = Field(default="")

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, value: str) -> str:
        value = value.lower().strip()
        if value not in {"development", "testing", "production"}:
            raise ValueError("Invalid environment")
        return value

    @field_validator("FRONTEND_ORIGINS", "ALLOWED_HOSTS")
    @classmethod
    def reject_wildcards(cls, value: str) -> str:
        entries = [x.strip() for x in value.split(",") if x.strip()]
        if not entries or "*" in entries:
            raise ValueError("Explicit origins/hosts are required")
        return value

    @property
    def cors_origins(self) -> list[str]:
        return [
            x.strip()
            for x in self.FRONTEND_ORIGINS.split(",")
            if x.strip()
        ]

    @property
    def allowed_hosts(self) -> list[str]:
        return [
            x.strip()
            for x in self.ALLOWED_HOSTS.split(",")
            if x.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
