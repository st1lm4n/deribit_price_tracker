import aiohttp
import asyncio
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DeribitClient:
    """Асинхронный клиент для API Deribit"""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def get_index_price(self, index_name: str) -> Optional[float]:
        """
        Получает индексную цену для указанного инструмента

        Args:
            index_name: Название индекса (например, 'btc_usd', 'eth_usd')

        Returns:
            Цена или None в случае ошибки
        """
        if not self.session:
            self.session = aiohttp.ClientSession()

        try:
            url = f"{self.base_url}/public/get_index_price"
            params = {"index_name": index_name}

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("result", {}).get("index_price")
                else:
                    logger.error(f"Error fetching price: {response.status}")
                    return None

        except Exception as e:
            logger.error(f"Exception in get_index_price: {str(e)}")
            return None

    async def get_multiple_prices(self, tickers: list) -> Dict[str, Optional[float]]:
        """
        Получает цены для нескольких тикеров асинхронно

        Args:
            tickers: Список тикеров

        Returns:
            Словарь {тикер: цена}
        """
        tasks = []
        async with aiohttp.ClientSession() as session:
            for ticker in tickers:
                task = self._fetch_single_price(session, ticker)
                tasks.append(task)

            results = await asyncio.gather(*tasks, return_exceptions=True)

        prices = {}
        for ticker, result in zip(tickers, results):
            if isinstance(result, Exception):
                logger.error(f"Error fetching {ticker}: {str(result)}")
                prices[ticker] = None
            else:
                prices[ticker] = result

        return prices

    async def _fetch_single_price(
        self, session: aiohttp.ClientSession, ticker: str
    ) -> Optional[float]:
        """Вспомогательный метод для получения одной цены"""
        try:
            url = f"{self.base_url}/public/get_index_price"
            params = {"index_name": ticker}

            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("result", {}).get("index_price")
                return None
        except Exception as e:
            logger.error(f"Error in _fetch_single_price for {ticker}: {str(e)}")
            raise
