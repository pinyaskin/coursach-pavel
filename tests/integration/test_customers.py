"""
Интеграционные тесты управления профилем покупателя.
"""

import pytest
import uuid
from httpx import AsyncClient


def unique_email(prefix="customer"):
    """Генерация уникального email для тестов"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


@pytest.mark.asyncio
async def test_get_customer_profile(client: AsyncClient):
    """Тест получения профиля покупателя"""
    email = unique_email("profile")
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Profile User",
            "phone": "+79991234567"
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
    
    # Получаем профиль
    response = await client.get(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email
    assert data["full_name"] == "Profile User"
    assert data["phone"] == "+79991234567"
    assert "customer_id" in data
    assert "registration_date" in data


@pytest.mark.asyncio
async def test_update_customer_profile(client: AsyncClient):
    """Тест обновления профиля покупателя"""
    email = unique_email("update")
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Original Name",
            "phone": "+79991111111"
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
    
    # Обновляем профиль
    response = await client.put(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Updated Name",
            "phone": "+79992222222"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["phone"] == "+79992222222"
    assert data["email"] == email  # email не изменился
    
    # Проверяем что профиль действительно обновился
    profile_response = await client.get(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    profile_data = profile_response.json()
    assert profile_data["full_name"] == "Updated Name"
    assert profile_data["phone"] == "+79992222222"


@pytest.mark.asyncio
async def test_update_customer_profile_partial(client: AsyncClient):
    """Тест частичного обновления профиля"""
    email = unique_email("partial")
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Original Name",
            "phone": "+79991111111"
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
    
    # Обновляем только имя
    response = await client.put(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "New Name Only"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "New Name Only"
    assert data["phone"] == "+79991111111"  # телефон не изменился


@pytest.mark.asyncio
async def test_customer_profile_unauthorized(client: AsyncClient):
    """Тест доступа к профилю без авторизации"""
    response = await client.get("/api/v1/customers/me")
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_employee_cannot_access_customer_profile(client: AsyncClient):
    """Тест что сотрудник не может получить профиль покупателя"""
    # Входим как сотрудник
    login_response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@shopeasy.ru",
            "password": "admin123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Пытаемся получить профиль покупателя
    response = await client.get(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_employee_cannot_update_as_customer(client: AsyncClient):
    """Тест что сотрудник не может обновить профиль как покупатель"""
    # Входим как сотрудник
    login_response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@shopeasy.ru",
            "password": "admin123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Пытаемся обновить профиль
    response = await client.put(
        "/api/v1/customers/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Hacker Name"
        }
    )
    
    assert response.status_code == 403
