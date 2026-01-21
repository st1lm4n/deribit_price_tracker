# app/celery_app/tasks.py
from celery import shared_task
import time
import logging
from app.services.deribit_client import DeribitClient
from app.database import SessionLocal, wait_for_db
from app.services.price_service import PriceService
from app.config import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def fetch_and_store_prices(self, tickers: list):
    """
    Задача Celery для получения цен с Deribit и сохранения в БД
    """
    try:
        logger.info(f"Starting price fetch for tickers: {tickers}")

        # Ждем готовности базы данных
        if not wait_for_db(max_retries=5, delay=2):
            logger.error("Database not ready, retrying later")
            raise self.retry(countdown=60)

        # Создаем клиент Deribit
        client = DeribitClient(base_url=settings.deribit_api_url)

        # Получаем цены асинхронно
        import asyncio

        async def fetch_prices():
            async with client:
                return await client.get_multiple_prices(tickers)

        prices = asyncio.run(fetch_prices())

        # Сохраняем в базу данных
        db = SessionLocal()
        try:
            price_service = PriceService(db)
            timestamp = int(time.time())

            saved_records = price_service.batch_save_prices(prices, timestamp)

            logger.info(f"Successfully saved {len(saved_records)} price records")
            return {
                "status": "success",
                "saved_records": len(saved_records),
                "timestamp": timestamp,
            }
        except Exception as e:
            logger.error(f"Error saving prices: {str(e)}")
            raise
        finally:
            db.close()

    except Exception as e:
        logger.error(f"Error in fetch_and_store_prices: {str(e)}")
        # Повторить через 60 секунд
        raise self.retry(exc=e, countdown=60)
