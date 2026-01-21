# app/celery_app/celery.py
from celery import Celery
from celery.schedules import crontab
import os

# Берем URL из переменных окружения
redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "deribit_tasks",
    broker=redis_url,
    backend=redis_url,
    include=["app.celery_app.tasks"],
)

# Конфигурация Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)

# Периодические задачи
celery_app.conf.beat_schedule = {
    "fetch-deribit-prices-every-minute": {
        "task": "app.celery_app.tasks.fetch_and_store_prices",
        "schedule": crontab(minute="*"),  # Каждую минуту
        "args": (["btc_usd", "eth_usd"],),
    },
}
