# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Deribit Price Tracker API",
    description="API для получения и хранения цен с криптобиржи Deribit",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Импортируем роутер
from app.api.endpoints import router as prices_router

app.include_router(prices_router)


@app.on_event("startup")
async def startup_event():
    try:
        from app.database import wait_for_db, engine, Base
        from app.models.price import Price

        # Ждем готовности базы данных
        if not wait_for_db():
            logger.error("Failed to connect to database. Exiting...")
            return

        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created!")

        # Проверяем подключение к БД
        with engine.connect() as conn:
            logger.info("Successfully connected to database")

    except Exception as e:
        logger.error(f"Error during startup: {e}")
        import traceback

        logger.error(traceback.format_exc())


@app.get("/")
async def root():
    return {
        "message": "Deribit Price Tracker API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    try:
        from app.database import engine

        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
