"""
Фикстуры для pytest.
Предоставляет клиент для тестирования API и сессию БД.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from typing import AsyncGenerator

from app.main import app
from app.database import get_db, Base


# URL тестовой базы данных (можно переопределить через переменную окружения)
TEST_DATABASE_URL = "postgresql+asyncpg://shopeasy:shopeasy_password@localhost:5432/shopeasy"


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """
    Создаёт тестовый движок SQLAlchemy.
    """
    engine = create_async_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True,
        echo=False,
    )
    
    # Создаём все таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Удаляем все таблицы после тестов
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Создаёт новую сессию БД для каждого теста.
    """
    async_session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with async_session_maker() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Создаёт асинхронный HTTP клиент для тестирования API.
    
    Подменяет зависимость get_db на тестовую сессию.
    """
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def anyio_backend():
    """
    Бэкенд для anyio (требуется для pytest-asyncio).
    """
    return "asyncio"


@pytest_asyncio.fixture(scope="function")
async def auth_token(client: AsyncClient, db_session: AsyncSession) -> str:
    """
    Создаёт тестового покупателя и возвращает токен доступа.
    """
    from app.models.customer import Customer
    from app.utils.security import hash_password
    
    # Создаём тестового покупателя
    customer = Customer(
        email="test_buyer@test.ru",
        full_name="Test Buyer",
        password_hash=hash_password("pass123"),
        phone="+79991234567"
    )
    db_session.add(customer)
    await db_session.commit()
    await db_session.refresh(customer)
    
    # Получаем токен
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "test_buyer@test.ru", "password": "pass123"}
    )
    
    return response.json()["access_token"]


@pytest_asyncio.fixture(scope="function")
async def manager_token(client: AsyncClient) -> str:
    """
    Возвращает токен доступа для менеджера.
    """
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
    )
    
    return response.json()["access_token"]


@pytest_asyncio.fixture(scope="function")
async def admin_token(client: AsyncClient) -> str:
    """
    Возвращает токен доступа для администратора.
    """
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@shopeasy.ru", "password": "admin123"}
    )
    
    return response.json()["access_token"]
