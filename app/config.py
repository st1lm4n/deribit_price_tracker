# app/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # База данных
    database_url: str = "postgresql+psycopg2://postgres:password@db:5432/deribit_prices"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # Deribit API
    deribit_api_url: str = "https://test.deribit.com/api/v2"

    # Celery
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"

    class Config:
        case_sensitive = False
        extra = "ignore"  # Игнорировать лишние переменные
        env_file = ".env"


settings = Settings()
