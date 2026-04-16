"""
ShopEasy Backend - основное приложение FastAPI
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import config
from app.database import check_db_connection, close_db_connection


# Настройка логирования
logging_config = config.logging
logging_level = getattr(logging, logging_config.get("level", "INFO").upper())
logging_format = logging_config.get("format", "text")

if logging_format == "json":
    try:
        from pythonjsonlogger import jsonlogger
        logging.basicConfig(
            level=logging_level,
            format='%(asctime)s %(name)s %(levelname)s %(message)s',
            handlers=[logging.StreamHandler()]
        )
        for handler in logging.root.handlers:
            handler.setFormatter(jsonlogger.JsonFormatter())
    except ImportError:
        # Если python-json-logger не установлен, используем текстовый формат
        logging.basicConfig(
            level=logging_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
else:
    logging.basicConfig(
        level=logging_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Управление жизненным циклом приложения.
    """
    # Startup
    logger.info("ShopEasy backend starting up...")
    db_connected = await check_db_connection()
    if db_connected:
        logger.info("Database connection established")
    else:
        logger.warning("Database connection failed")
    
    yield
    
    # Shutdown
    logger.info("ShopEasy backend shutting down...")
    await close_db_connection()


# Создание приложения FastAPI
app_config = config.app
app = FastAPI(
    title=app_config.get("name", "ShopEasy"),
    description="API для интернет-магазина ShopEasy",
    version="0.1.0",
    lifespan=lifespan,
)

# Настройка CORS
cors_config = config.cors
if cors_config:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_config.get("allow_origins", ["*"]),
        allow_credentials=cors_config.get("allow_credentials", True),
        allow_methods=cors_config.get("allow_methods", ["*"]),
        allow_headers=cors_config.get("allow_headers", ["*"]),
    )


# Модели для ответов
class HealthResponse(BaseModel):
    """Ответ health-check endpoint"""
    status: str
    service: str
    db: str


class ErrorResponse(BaseModel):
    """Ответ при ошибке"""
    success: bool = False
    error: str


# Endpoints
@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Проверка работоспособности сервиса.

    Returns:
        HealthResponse: Статус сервиса и подключения к БД
    """
    db_status = "connected" if await check_db_connection() else "disconnected"

    return HealthResponse(
        status="ok",
        service=app_config.get("name", "ShopEasy"),
        db=db_status
    )


@app.get("/", tags=["Root"])
async def root():
    """
    Корневой endpoint.
    """
    return {
        "message": "Welcome to ShopEasy API",
        "docs": "/docs",
        "health": "/health"
    }


# Подключение роутеров
api_prefix = app_config.get("api_prefix", "/api/v1")

from app.routers import auth, customers, addresses, categories, suppliers, products, inventory, orders, payments, shipments, reviews, employees, wishlist
app.include_router(auth.router, prefix=api_prefix)
app.include_router(customers.router, prefix=api_prefix)
app.include_router(addresses.router, prefix=api_prefix)
app.include_router(categories.router, prefix=api_prefix)
app.include_router(suppliers.router, prefix=api_prefix)
app.include_router(products.router, prefix=api_prefix)
app.include_router(inventory.router, prefix=api_prefix)
app.include_router(orders.router, prefix=api_prefix)
app.include_router(payments.router, prefix=api_prefix)
app.include_router(shipments.router, prefix=api_prefix)
app.include_router(reviews.router, prefix=api_prefix)
app.include_router(employees.router, prefix=api_prefix)
app.include_router(wishlist.router, prefix=api_prefix)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=app_config.get("host", "0.0.0.0"),
        port=app_config.get("port", 8000),
        reload=app_config.get("env", "development") == "development",
    )
