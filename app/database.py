# app/database.py
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings
import time
import logging

logger = logging.getLogger(__name__)

# Используем URL из настроек
DATABASE_URL = settings.database_url

logger.info(f"Connecting to database with URL: {DATABASE_URL}")

# Создаем engine с настройками для переподключения
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Проверяем подключение перед использованием
    pool_recycle=3600,  # Пересоздаем соединения каждый час
    echo=False,  # Логирование SQL запросов в debug режиме
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def wait_for_db(max_retries: int = 30, delay: int = 2) -> bool:
    """Ждем пока база данных будет готова"""
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection successful!")
            return True
        except Exception as e:
            logger.warning(f"Attempt {i + 1}/{max_retries}: Database not ready - {e}")
            time.sleep(delay)

    logger.error("Could not connect to database after all retries")
    return False


def create_tables():
    """Создает все таблицы в базе данных"""
    try:
        from app.models.price import Price

        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")

        # Создаем дополнительные индексы
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_prices_ticker_timestamp 
                ON prices (ticker, timestamp DESC);
            """))
            conn.commit()
            logger.info("Additional indexes created")

        return True
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        return False
