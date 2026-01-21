from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.services.price_service import PriceService
from app.models.price import Price

router = APIRouter(prefix="/api/prices", tags=["prices"])


@router.get("/")
def get_all_prices(
    ticker: str = Query(..., description="Тикер валюты (например, btc_usd)"),
    limit: int = Query(100, description="Максимальное количество записей"),
    db: Session = Depends(get_db),
) -> List[dict]:
    """
    Получить все сохраненные данные по указанной валюте
    """
    price_service = PriceService(db)
    prices = price_service.get_all_prices(ticker, limit)

    return [price.to_dict() for price in prices]


@router.get("/last")
def get_last_price(
    ticker: str = Query(..., description="Тикер валюты (например, btc_usd)"),
    db: Session = Depends(get_db),
) -> dict:
    """
    Получить последнюю цену валюты
    """
    price_service = PriceService(db)
    price = price_service.get_last_price(ticker)

    if not price:
        raise HTTPException(status_code=404, detail=f"No prices found for {ticker}")

    return price.to_dict()


@router.get("/filter")
def get_prices_by_date(
    ticker: str = Query(..., description="Тикер валюты (например, btc_usd)"),
    date: str = Query(..., description="Дата в формате YYYY-MM-DD"),
    db: Session = Depends(get_db),
) -> List[dict]:
    """
    Получить цену валюты с фильтром по дате
    """
    # Проверяем формат даты
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=400, detail="Invalid date format. Use YYYY-MM-DD"
        )

    price_service = PriceService(db)
    prices = price_service.get_prices_by_date(ticker, date)

    return [price.to_dict() for price in prices]


@router.get("/status")
def get_service_status() -> dict:
    """
    Получить статус сервиса
    """
    return {
        "status": "running",
        "timestamp": int(datetime.utcnow().timestamp()),
        "supported_tickers": ["btc_usd", "eth_usd"],
    }
