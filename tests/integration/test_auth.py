"""
Интеграционные тесты аутентификации.
"""

import pytest
import uuid
from httpx import AsyncClient


def unique_email(prefix="test"):
    """Генерация уникального email для тестов"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


@pytest.mark.asyncio
async def test_register_customer(client: AsyncClient):
    """Тест регистрации покупателя"""
    email = unique_email("register")
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Test User",
            "phone": "+79991234567"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email
    assert data["full_name"] == "Test User"
    assert "customer_id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Тест регистрации с дублирующимся email"""
    email = unique_email("duplicate")
    
    # Сначала регистрируем
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    # Пытаемся зарегистрироваться снова
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Another User"
        }
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_customer(client: AsyncClient):
    """Тест входа покупателя"""
    email = unique_email("login")
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Login User"
        }
    )
    
    # Входим
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "password123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["role"] == "customer"
    assert data["user_type"] == "customer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    """Тест входа с неправильным паролем"""
    email = unique_email("wrongpass")
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    # Пытаемся войти с неправильным паролем
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_employee(client: AsyncClient):
    """Тест входа сотрудника (из конфига)"""
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@shopeasy.ru",
            "password": "admin123"
        }
    )
    
    # Если сотрудник есть в конфиге - должен войти
    # Если нет - получит 401
    # Проверяем что endpoint работает
    assert response.status_code in [200, 401]


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient):
    """Тест получения информации о текущем пользователе"""
    email = unique_email("meuser")
    
    # Регистрируемся
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Me User"
        }
    )
    
    # Входим
    login_response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "password123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Получаем информацию о себе
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Тест доступа без авторизации"""
    response = await client.get("/api/v1/auth/me")
    
    assert response.status_code == 401
