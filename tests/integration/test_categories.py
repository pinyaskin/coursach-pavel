"""
Интеграционные тесты управления категориями.
"""

import pytest
from httpx import AsyncClient


async def get_admin_token(client: AsyncClient):
    """Получить токен администратора"""
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@shopeasy.ru",
            "password": "admin123"
        }
    )
    return response.json()["access_token"]


async def get_customer_token(client: AsyncClient):
    """Получить токен покупателя"""
    # Регистрируем покупателя
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "category_tester@test.ru",
            "password": "password123",
            "full_name": "Category Tester"
        }
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "category_tester@test.ru",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_get_categories_empty(client: AsyncClient):
    """Тест получения пустого списка категорий"""
    response = await client.get("/api/v1/categories")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_category_admin(client: AsyncClient):
    """Тест создания категории администратором"""
    token = await get_admin_token(client)
    
    response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Электроника",
            "description": "Электронные устройства"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Электроника"
    assert data["description"] == "Электронные устройства"
    assert "category_id" in data


@pytest.mark.asyncio
async def test_create_category_customer(client: AsyncClient):
    """Тест создания категории покупателем (должен быть forbidden)"""
    token = await get_customer_token(client)
    
    response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Одежда",
            "description": "Одежда и аксессуары"
        }
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_category_customer_forbidden(client: AsyncClient):
    """Тест что покупатель не может создать категорию (дублирующая проверка)"""
    token = await get_customer_token(client)
    
    response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Category",
            "description": "Test"
        }
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_child_category(client: AsyncClient):
    """Тест создания дочерней категории"""
    token = await get_admin_token(client)
    
    # Создаем родительскую категорию
    parent_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Телефоны",
            "description": "Мобильные телефоны"
        }
    )
    
    parent_id = parent_response.json()["category_id"]
    
    # Создаем дочернюю категорию
    child_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Смартфоны",
            "description": "Смартфоны и телефоны",
            "parent_category_id": parent_id
        }
    )
    
    assert child_response.status_code == 201
    data = child_response.json()
    assert data["name"] == "Смартфоны"
    assert data["parent_category_id"] == parent_id


@pytest.mark.asyncio
async def test_get_category_with_children(client: AsyncClient):
    """Тест получения категории с дочерними"""
    token = await get_admin_token(client)
    
    # Создаем родительскую категорию
    parent_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Компьютеры",
            "description": "Компьютеры и комплектующие"
        }
    )
    
    parent_id = parent_response.json()["category_id"]
    
    # Создаем дочернюю категорию
    await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Ноутбуки",
            "description": "Ноутбуки и ультрабуки",
            "parent_category_id": parent_id
        }
    )
    
    # Получаем родительскую категорию
    response = await client.get(f"/api/v1/categories/{parent_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Компьютеры"
    # Проверяем что категория имеет parent_category_id=None (корневая)
    assert data["parent_category_id"] is None


@pytest.mark.asyncio
async def test_update_category(client: AsyncClient):
    """Тест обновления категории"""
    token = await get_admin_token(client)
    
    # Создаем категорию
    create_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Старое название",
            "description": "Старое описание"
        }
    )
    
    category_id = create_response.json()["category_id"]
    
    # Обновляем категорию
    update_response = await client.put(
        f"/api/v1/categories/{category_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Новое название",
            "description": "Новое описание"
        }
    )
    
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["name"] == "Новое название"
    assert data["description"] == "Новое описание"


@pytest.mark.asyncio
async def test_delete_category_admin(client: AsyncClient):
    """Тест удаления категории администратором"""
    token = await get_admin_token(client)
    
    # Создаем категорию
    create_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "На удаление",
            "description": "Будет удалена"
        }
    )
    
    category_id = create_response.json()["category_id"]
    
    # Удаляем категорию
    delete_response = await client.delete(
        f"/api/v1/categories/{category_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert delete_response.status_code == 204
    
    # Проверяем что категория удалена
    get_response = await client.get(f"/api/v1/categories/{category_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_category_with_children_forbidden(client: AsyncClient):
    """Тест что нельзя удалить категорию с дочерними"""
    token = await get_admin_token(client)
    
    # Создаем родительскую категорию
    parent_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Родительская",
            "description": "С дочерней"
        }
    )
    
    parent_id = parent_response.json()["category_id"]
    
    # Создаем дочернюю категорию
    await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Дочерняя",
            "description": "Дочерняя категория",
            "parent_category_id": parent_id
        }
    )
    
    # Пытаемся удалить родительскую
    delete_response = await client.delete(
        f"/api/v1/categories/{parent_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert delete_response.status_code == 400


@pytest.mark.asyncio
async def test_delete_category_customer_forbidden(client: AsyncClient):
    """Тест что покупатель не может удалять категории"""
    token = await get_customer_token(client)
    
    # Создаем категорию админом
    admin_token = await get_admin_token(client)
    create_response = await client.post(
        "/api/v1/categories",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "На удаление покупателем",
            "description": "Попытка удаления"
        }
    )
    
    category_id = create_response.json()["category_id"]
    
    # Пытаемся удалить категорию покупателем
    delete_response = await client.delete(
        f"/api/v1/categories/{category_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert delete_response.status_code == 403


@pytest.mark.asyncio
async def test_categories_unauthorized(client: AsyncClient):
    """Тест что создание/обновление/удаление недоступно без авторизации"""
    # POST без авторизации
    response = await client.post(
        "/api/v1/categories",
        json={
            "name": "Test",
            "description": "Test"
        }
    )
    assert response.status_code == 401
    
    # PUT без авторизации
    response = await client.put(
        "/api/v1/categories/1",
        json={
            "name": "Test"
        }
    )
    assert response.status_code == 401
    
    # DELETE без авторизации
    response = await client.delete("/api/v1/categories/1")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_category_not_found(client: AsyncClient):
    """Тест получения несуществующей категории"""
    response = await client.get("/api/v1/categories/99999")
    
    assert response.status_code == 404
