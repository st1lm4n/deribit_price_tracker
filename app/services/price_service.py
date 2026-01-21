from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from app.models.price import Price
import logging

logger = logging.getLogger(__name__)


class PriceService:
    """Сервис для работы с ценами в базе данных"""

    def __init__(self, db: Session):
        self.db = db

    def save_price(self, ticker: str, price: float, timestamp: int) -> Price:
        """
        Сохраняет цену в базу данных

        Args:
            ticker: Тикер валюты
            price: Цена
            timestamp: Время в UNIX timestamp

        Returns:
            Сохраненная запись
        """
        price_record = Price(ticker=ticker, price=price, timestamp=timestamp)

        self.db.add(price_record)
        self.db.commit()
        self.db.refresh(price_record)

        logger.info(f"Saved price for {ticker}: {price} at {timestamp}")
        return price_record

    def get_all_prices(self, ticker: str, limit: int = 1000) -> List[Price]:
        """
        Получает все сохраненные цены для указанного тикера

        Args:
            ticker: Тикер валюты
            limit: Максимальное количество записей

        Returns:
            Список записей
        """
        return (
            self.db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .limit(limit)
            .all()
        )

    def get_last_price(self, ticker: str) -> Optional[Price]:
        """
        Получает последнюю цену для указанного тикера

        Args:
            ticker: Тикер валюты

        Returns:
            Последняя запись или None
        """
        return (
            self.db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .first()
        )

    def get_prices_by_date(self, ticker: str, date_str: str) -> List[Price]:
        """
        Получает цены за указанную дату

        Args:
            ticker: Тикер валюты
            date_str: Дата в формате YYYY-MM-DD

        Returns:
            Список записей за указанную дату
        """
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d")
            start_timestamp = int(target_date.timestamp())
            end_timestamp = int((target_date + timedelta(days=1)).timestamp())

            return (
                self.db.query(Price)
                .filter(
                    Price.ticker == ticker,
                    Price.timestamp >= start_timestamp,
                    Price.timestamp < end_timestamp,
                )
                .order_by(Price.timestamp)
                .all()
            )

        except ValueError:
            logger.error(f"Invalid date format: {date_str}")
            return []

    def batch_save_prices(
        self, prices: Dict[str, float], timestamp: int
    ) -> List[Price]:
        """
        Сохраняет несколько цен одновременно

        Args:
            prices: Словарь {тикер: цена}
            timestamp: Время в UNIX timestamp

        Returns:
            Список сохраненных записей
        """
        records = []
        for ticker, price in prices.items():
            if price is not None:
                record = Price(ticker=ticker, price=price, timestamp=timestamp)
                self.db.add(record)
                records.append(record)

        self.db.commit()

        for record in records:
            self.db.refresh(record)

        logger.info(f"Saved {len(records)} price records")
        return records
