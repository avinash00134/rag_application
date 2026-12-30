from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: str = "production"
    secret_key: str = Field(min_length=32)
    database_url: str
    access_minutes: int = 15
    refresh_days: int = 7
    log_dir: str = "logs"

@lru_cache
def get_settings() -> Settings:
    return Settings()
