"""
Интеграционные тесты управления поставщиками.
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
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "supplier_tester@test.ru",
            "password": "password123",
            "full_name": "Supplier Tester"
        }
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "supplier_tester@test.ru",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_get_suppliers_empty(client: AsyncClient):
    """Тест получения пустого списка поставщиков"""
    token = await get_admin_token(client)
    
    response = await client.get(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_supplier_admin(client: AsyncClient):
    """Тест создания поставщика администратором"""
    token = await get_admin_token(client)
    
    response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "ООО Ромашка",
            "contact_info": "info@romashka.ru"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "ООО Ромашка"
    assert data["contact_info"] == "info@romashka.ru"
    assert "supplier_id" in data


@pytest.mark.asyncio
async def test_get_supplier_by_id(client: AsyncClient):
    """Тест получения поставщика по ID"""
    token = await get_admin_token(client)
    
    # Создаем поставщика
    create_response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Тест Поставщик",
            "contact_info": "test@example.com"
        }
    )
    
    supplier_id = create_response.json()["supplier_id"]
    
    # Получаем поставщика
    response = await client.get(
        f"/api/v1/suppliers/{supplier_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["supplier_id"] == supplier_id
    assert data["name"] == "Тест Поставщик"


@pytest.mark.asyncio
async def test_update_supplier(client: AsyncClient):
    """Тест обновления поставщика"""
    token = await get_admin_token(client)
    
    # Создаем поставщика
    create_response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Старое Название",
            "contact_info": "old@example.com"
        }
    )
    
    supplier_id = create_response.json()["supplier_id"]
    
    # Обновляем поставщика
    update_response = await client.put(
        f"/api/v1/suppliers/{supplier_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Новое Название",
            "contact_info": "new@example.com"
        }
    )
    
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["name"] == "Новое Название"
    assert data["contact_info"] == "new@example.com"


@pytest.mark.asyncio
async def test_delete_supplier_admin(client: AsyncClient):
    """Тест удаления поставщика администратором"""
    token = await get_admin_token(client)
    
    # Создаем поставщика
    create_response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "На удаление",
            "contact_info": "delete@example.com"
        }
    )
    
    supplier_id = create_response.json()["supplier_id"]
    
    # Удаляем поставщика
    delete_response = await client.delete(
        f"/api/v1/suppliers/{supplier_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert delete_response.status_code == 204
    
    # Проверяем что поставщик удален
    get_response = await client.get(
        f"/api/v1/suppliers/{supplier_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_suppliers_customer_forbidden(client: AsyncClient):
    """Тест что покупатель не может управлять поставщиками"""
    token = await get_customer_token(client)
    
    # GET
    response = await client.get(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
    
    # POST
    response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Supplier",
            "contact_info": "test@example.com"
        }
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_supplier_delete_customer_forbidden(client: AsyncClient):
    """Тест что покупатель не может удалять поставщиков"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем поставщика админом
    create_response = await client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "На удаление покупателем",
            "contact_info": "test@example.com"
        }
    )
    
    supplier_id = create_response.json()["supplier_id"]
    
    # Пытаемся удалить покупателем
    delete_response = await client.delete(
        f"/api/v1/suppliers/{supplier_id}",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    
    assert delete_response.status_code == 403


@pytest.mark.asyncio
async def test_get_supplier_not_found(client: AsyncClient):
    """Тест получения несуществующего поставщика"""
    token = await get_admin_token(client)
    
    response = await client.get(
        "/api/v1/suppliers/99999",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_suppliers_unauthorized(client: AsyncClient):
    """Тест что CRUD операции недоступны без авторизации"""
    # GET
    response = await client.get("/api/v1/suppliers")
    assert response.status_code == 401
    
    # POST
    response = await client.post(
        "/api/v1/suppliers",
        json={
            "name": "Test",
            "contact_info": "test"
        }
    )
    assert response.status_code == 401
    
    # PUT
    response = await client.put("/api/v1/suppliers/1")
    assert response.status_code == 401
    
    # DELETE
    response = await client.delete("/api/v1/suppliers/1")
    assert response.status_code == 401
