from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Monopoly Timisoara API"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./monopoly.db"
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    auth_cookie_secure: bool = False
    start_money: int = 1500
    start_bonus: int = 200
    min_players: int = 2
    max_players: int = 6
    max_rounds: int = 25

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
