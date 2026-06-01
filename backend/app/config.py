from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_name: str = "porterhouse-inspired-equity-model"
    app_version: str = "0.1.0"
    database_url: str = "sqlite:///./porterhouse_model.db"
    frontend_origin: str = "http://localhost:3000"

    polygon_api_key: str = ""
    polygon_requests_per_minute: int = 5
    polygon_max_retries: int = 3
    alpha_vantage_api_key: str = ""
    openai_api_key: str = ""
    sec_user_agent: str = "porterhouse-inspired-model/0.1 contact@example.com"

    default_universe: str = "russell_1000_subset"
    russell_1000_subset_size: int = 250
    default_cash_proxy: str = "SGOV"
    max_backtest_years: int = 10

    min_market_cap: float = 10_000_000_000
    min_average_dollar_volume_60d: float = 25_000_000
    allow_synthetic_fallback: bool = False
    allow_sample_fundamentals_fallback: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
