"""
Интеграционные тесты для health-check endpoint.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    """
    Тест проверки health-check endpoint.
    
    Проверяет:
    - Статус код 200
    - Структуру ответа
    - Значение status = "ok"
    """
    response = await client.get("/health")
    
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "ShopEasy"
    assert "db" in data
    assert data["db"] in ["connected", "disconnected"]


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """
    Тест корневого endpoint.
    """
    response = await client.get("/")
    
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "docs" in data
    assert "health" in data


@pytest.mark.asyncio
async def test_health_db_status(client: AsyncClient):
    """
    Тест проверки статуса подключения к БД.
    
    Если БД подключена - проверяем что статус "connected".
    """
    response = await client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    # Проверяем что поле db существует
    assert "db" in data
    
    # Если БД доступна, проверяем статус
    if data["db"] == "connected":
        assert data["status"] == "ok"
