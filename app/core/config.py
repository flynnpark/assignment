from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "Aitrics Assignment"
    api_v1_str: str = "/api/v1"
    database_url: str = "sqlite+aiosqlite:///./sql_app.db"

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
