from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


SRC_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_URL = f"sqlite:///{(SRC_DIR / 'labour_erp.db').resolve().as_posix()}"
DEFAULT_CORS_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"


def normalize_database_url(url: str) -> str:
    normalized = url.strip()
    if normalized.startswith("postgres://"):
        normalized = "postgresql+psycopg2://" + normalized[len("postgres://") :]
    elif normalized.startswith("postgresql://") and "+psycopg2" not in normalized:
        normalized = "postgresql+psycopg2://" + normalized[len("postgresql://") :]

    is_postgres = normalized.startswith("postgresql")
    is_local = "localhost" in normalized or "127.0.0.1" in normalized
    if is_postgres and not is_local and "sslmode=" not in normalized:
        separator = "&" if "?" in normalized else "?"
        normalized = f"{normalized}{separator}sslmode=require"
    return normalized


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    project_name: str = "Labour ERP API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = Field(default=DEFAULT_DATABASE_URL)
    jwt_secret_key: str = Field(default="change-this-in-production", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: str = Field(default=DEFAULT_CORS_ORIGINS)

    @field_validator("database_url")
    @classmethod
    def coerce_database_url(cls, value: str) -> str:
        return normalize_database_url(value)

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def sqlite_connect_args(self) -> dict[str, bool]:
        if self.is_sqlite:
            return {"check_same_thread": False}
        return {}

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [item.strip() for item in self.cors_origins.split(",")]
        return [item for item in origins if item]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
