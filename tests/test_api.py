import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

from app.main import app
from app.database import get_db
from app.models.price import Base, Price

# Тестовая база данных
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="function")
def setup_database():
    # Создаем таблицы
    Base.metadata.create_all(bind=engine)
    yield
    # Удаляем таблицы после тестов
    Base.metadata.drop_all(bind=engine)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_all_prices_empty(setup_database):
    response = client.get("/api/prices/?ticker=btc_usd")
    assert response.status_code == 200
    assert response.json() == []


def test_get_last_price_not_found(setup_database):
    response = client.get("/api/prices/last?ticker=btc_usd")
    assert response.status_code == 404


def test_get_prices_by_date_invalid_format(setup_database):
    response = client.get("/api/prices/filter?ticker=btc_usd&date=invalid")
    assert response.status_code == 400


def test_full_flow(setup_database):
    # Добавляем тестовые данные
    db = TestingSessionLocal()

    now = int(datetime.utcnow().timestamp())
    yesterday = int((datetime.utcnow() - timedelta(days=1)).timestamp())

    # Добавляем цены
    prices = [
        Price(ticker="btc_usd", price=45000.0, timestamp=now),
        Price(ticker="btc_usd", price=45500.0, timestamp=now - 300),
        Price(ticker="btc_usd", price=44000.0, timestamp=yesterday),
        Price(ticker="eth_usd", price=2500.0, timestamp=now),
    ]

    for price in prices:
        db.add(price)
    db.commit()
    db.close()

    # Тестируем получение всех цен
    response = client.get("/api/prices/?ticker=btc_usd")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

    # Тестируем получение последней цены
    response = client.get("/api/prices/last?ticker=btc_usd")
    assert response.status_code == 200
    data = response.json()
    assert data["price"] == 45000.0

    # Тестируем фильтрацию по дате
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    response = client.get(f"/api/prices/filter?ticker=btc_usd&date={today_str}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2  # Только сегодняшние цены
