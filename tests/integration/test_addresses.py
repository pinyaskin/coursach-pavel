"""
Интеграционные тесты управления адресами.
"""

import pytest
import uuid
from httpx import AsyncClient


def unique_email(prefix="address"):
    """Генерация уникального email для тестов"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"


async def register_and_login(client: AsyncClient, email: str = None):
    """Вспомогательная функция для регистрации и входа"""
    if email is None:
        email = unique_email()
    
    # Регистрируемся
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Test User",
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
    
    return login_response.json()["access_token"]


@pytest.mark.asyncio
async def test_create_address(client: AsyncClient):
    """Тест создания адреса"""
    token = await register_and_login(client)
    
    response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "country": "Россия",
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "apartment": "25",
            "postal_code": "101000",
            "address_type": "delivery"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["city"] == "Москва"
    assert data["street"] == "ул. Пушкина"
    assert data["house"] == "10"
    assert data["address_type"] == "delivery"
    assert "address_id" in data


@pytest.mark.asyncio
async def test_get_addresses_list(client: AsyncClient):
    """Тест получения списка адресов"""
    token = await register_and_login(client)
    
    # Создаем адрес
    await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    # Получаем список
    response = await client.get(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["city"] == "Москва"


@pytest.mark.asyncio
async def test_get_address_by_id(client: AsyncClient):
    """Тест получения адреса по ID"""
    token = await register_and_login(client)
    
    # Создаем адрес
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "city": "Санкт-Петербург",
            "street": "Невский проспект",
            "house": "50",
            "address_type": "payment"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Получаем адрес
    response = await client.get(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["address_id"] == address_id
    assert data["city"] == "Санкт-Петербург"
    assert data["address_type"] == "payment"


@pytest.mark.asyncio
async def test_update_address(client: AsyncClient):
    """Тест обновления адреса"""
    token = await register_and_login(client)
    
    # Создаем адрес
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Обновляем адрес
    response = await client.put(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "city": "Казань",
            "street": "ул. Баумана"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["city"] == "Казань"
    assert data["street"] == "ул. Баумана"
    assert data["house"] == "10"  # не изменился


@pytest.mark.asyncio
async def test_delete_address(client: AsyncClient):
    """Тест удаления адреса"""
    token = await register_and_login(client)
    
    # Создаем адрес
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Удаляем адрес
    response = await client.delete(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 204
    
    # Проверяем что адрес удален
    get_response = await client.get(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_cannot_access_other_customer_address(client: AsyncClient):
    """Тест что нельзя получить адрес другого покупателя"""
    # Регистрируем первого покупателя
    token1 = await register_and_login(client, unique_email("user1"))
    
    # Создаем адрес первому покупателю
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Регистрируем второго покупателя
    token2 = await register_and_login(client, unique_email("user2"))
    
    # Пытаемся получить адрес первого покупателя
    response = await client.get(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cannot_update_other_customer_address(client: AsyncClient):
    """Тест что нельзя обновить адрес другого покупателя"""
    # Регистрируем первого покупателя
    token1 = await register_and_login(client, unique_email("user1"))
    
    # Создаем адрес первому покупателю
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Регистрируем второго покупателя
    token2 = await register_and_login(client, unique_email("user2"))
    
    # Пытаемся обновить адрес первого покупателя
    response = await client.put(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token2}"},
        json={
            "city": "Казань"
        }
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cannot_delete_other_customer_address(client: AsyncClient):
    """Тест что нельзя удалить адрес другого покупателя"""
    # Регистрируем первого покупателя
    token1 = await register_and_login(client, unique_email("user1"))
    
    # Создаем адрес первому покупателю
    create_response = await client.post(
        "/api/v1/addresses",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    
    address_id = create_response.json()["address_id"]
    
    # Регистрируем второго покупателя
    token2 = await register_and_login(client, unique_email("user2"))
    
    # Пытаемся удалить адрес первого покупателя
    response = await client.delete(
        f"/api/v1/addresses/{address_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_addresses_unauthorized(client: AsyncClient):
    """Тест доступа к адресам без авторизации"""
    response = await client.get("/api/v1/addresses")
    assert response.status_code == 401
    
    response = await client.post(
        "/api/v1/addresses",
        json={
            "city": "Москва",
            "street": "ул. Пушкина",
            "house": "10",
            "address_type": "delivery"
        }
    )
    assert response.status_code == 401
