from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "COEVAD FatraPro"
    environment: str = "development"
    secret_key: str = Field(default="development-secret-change-me-at-least-32-chars", min_length=32)
    access_token_expire_minutes: int = 480
    database_url: str = "sqlite:///./coevad.db"
    cookie_secure: bool = False
    auto_seed: bool = True
    admin_name: str = "Administrateur COEVAD"
    admin_email: str = "admin@coevad.ht"
    admin_password: str = "admin123"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def normalized_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+psycopg://", 1)
        if url.startswith("postgresql://") and "+psycopg" not in url:
            return url.replace("postgresql://", "postgresql+psycopg://", 1)
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
