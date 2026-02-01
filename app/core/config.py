from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "Aitrics Assignment"
    api_v1_str: str = "/api/v1"
    # Database
    database_url: str = "sqlite+aiosqlite:///./sql_app.db"

    # Inference
    vital_risk_time_window_hours: int = 24

    # Security
    api_token: str = "valid-token"

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
