"""
Модуль подключения к базе данных.
Использует SQLAlchemy с asyncpg для асинхронной работы с PostgreSQL.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from typing import AsyncGenerator

from app.config import config


class Base(DeclarativeBase):
    """Базовый класс для всех моделей"""
    pass


# Получаем настройки БД из переменной окружения или конфигурации
DATABASE_URL = os.getenv("DATABASE_URL") or config.database.get("url", "postgresql+asyncpg://shopeasy:shopeasy_password@localhost:5432/shopeasy")
POOL_SIZE = config.database.get("pool_size", 10)
POOL_PRE_PING = config.database.get("pool_pre_ping", True)

# Создаем асинхронный движок
engine = create_async_engine(
    DATABASE_URL,
    pool_size=POOL_SIZE,
    pool_pre_ping=POOL_PRE_PING,
    echo=False,  # Включить для отладки SQL запросов
)

# Фабрика сессий
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Зависимость FastAPI для получения сессии БД.
    
    Yields:
        AsyncSession: Асинхронная сессия SQLAlchemy
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_db_session() -> AsyncSession:
    """
    Утилита для получения сессии БД вне контекста FastAPI.
    Используется в тестах и скриптах.
    
    Returns:
        AsyncSession: Асинхронная сессия SQLAlchemy
    """
    return async_session_maker()


async def check_db_connection() -> bool:
    """
    Проверка подключения к базе данных.
    
    Returns:
        bool: True если подключение успешно
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def close_db_connection():
    """Закрытие подключения к базе данных"""
    await engine.dispose()
