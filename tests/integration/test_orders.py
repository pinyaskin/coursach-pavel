"""
Интеграционные тесты управления заказами.
"""

import pytest
from httpx import AsyncClient
from decimal import Decimal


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


async def get_manager_token(client: AsyncClient):
    """Получить токен менеджера"""
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "manager@shopeasy.ru",
            "password": "manager123"
        }
    )
    return response.json()["access_token"]


async def get_customer_token(client: AsyncClient):
    """Получить токен покупателя"""
    # Регистрируем нового покупателя
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "order_tester@test.ru",
            "password": "password123",
            "full_name": "Order Tester"
        }
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "order_tester@test.ru",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


async def create_test_product(client: AsyncClient, token: str, sku: str):
    """Создать тестовый товар"""
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": sku,
            "name": f"Товар {sku}",
            "price": "100.00"
        }
    )
    return response.json()["product_id"]


async def setup_inventory(client: AsyncClient, token: str, product_id: int, quantity: int):
    """Настроить остатки товара"""
    await client.put(
        f"/api/v1/inventory/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"quantity": quantity}
    )


@pytest.mark.asyncio
async def test_get_orders_empty(client: AsyncClient):
    """Тест получения пустого списка заказов"""
    token = await get_customer_token(client)
    
    response = await client.get(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_create_order_customer(client: AsyncClient):
    """Тест создания заказа покупателем"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар с остатками
    product_id = await create_test_product(client, admin_token, "ORD-TEST-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    # Создаем заказ
    response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [
                {"product_id": product_id, "quantity": 2}
            ],
            "notes": "Тестовый заказ"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["order_status"] == "pending"
    assert data["notes"] == "Тестовый заказ"
    assert "order_id" in data
    assert data["total_amount"] == "200.00"  # 2 * 100.00


@pytest.mark.asyncio
async def test_create_order_insufficient_inventory(client: AsyncClient):
    """Тест создания заказа при недостаточном количестве товара"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар с малыми остатками
    product_id = await create_test_product(client, admin_token, "ORD-INS-001")
    await setup_inventory(client, admin_token, product_id, 1)  # Только 1 штука
    
    # Пытаемся заказать больше чем есть
    response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [
                {"product_id": product_id, "quantity": 10}
            ]
        }
    )
    
    assert response.status_code == 400
    assert "Недостаточно" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_order_by_id(client: AsyncClient):
    """Тест получения заказа по ID"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар и заказ
    product_id = await create_test_product(client, admin_token, "ORD-GET-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [{"product_id": product_id, "quantity": 1}]
        }
    )
    
    order_id = create_response.json()["order_id"]
    
    # Получаем заказ
    response = await client.get(
        f"/api/v1/orders/{order_id}",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["order_id"] == order_id


@pytest.mark.asyncio
async def test_update_order_status_manager(client: AsyncClient):
    """Тест обновления статуса заказа менеджером"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар и заказ
    product_id = await create_test_product(client, admin_token, "ORD-STATUS-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [{"product_id": product_id, "quantity": 1}]
        }
    )
    
    order_id = create_response.json()["order_id"]
    
    # Обновляем статус (admin тоже может)
    response = await client.put(
        f"/api/v1/orders/{order_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"order_status": "confirmed"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["order_status"] == "confirmed"


@pytest.mark.asyncio
async def test_update_order_status_invalid(client: AsyncClient):
    """Тест обновления статуса с неверным значением"""
    admin_token = await get_admin_token(client)
    customer_token = await get_customer_token(client)
    
    # Создаем товар и заказ сначала
    product_id = await create_test_product(client, admin_token, "ORD-INV-STATUS-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"items": [{"product_id": product_id, "quantity": 1}]}
    )
    order_id = create_response.json()["order_id"]
    
    # Теперь пробуем неверный статус
    response = await client.put(
        f"/api/v1/orders/{order_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"order_status": "invalid_status"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_order_items(client: AsyncClient):
    """Тест получения позиций заказа"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар и заказ
    product_id = await create_test_product(client, admin_token, "ORD-ITEMS-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [
                {"product_id": product_id, "quantity": 2}
            ]
        }
    )
    
    order_id = create_response.json()["order_id"]
    
    # Получаем позиции
    response = await client.get(
        f"/api/v1/orders/{order_id}/items",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["quantity"] == 2


@pytest.mark.asyncio
async def test_add_order_item_manager(client: AsyncClient):
    """Тест добавления позиции в заказ менеджером"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товары
    product_id_1 = await create_test_product(client, admin_token, "ORD-ADD-001")
    product_id_2 = await create_test_product(client, admin_token, "ORD-ADD-002")
    await setup_inventory(client, admin_token, product_id_1, 100)
    await setup_inventory(client, admin_token, product_id_2, 100)
    
    # Создаем заказ с одним товаром
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [{"product_id": product_id_1, "quantity": 1}]
        }
    )
    
    order_id = create_response.json()["order_id"]
    
    # Добавляем вторую позицию
    response = await client.post(
        f"/api/v1/orders/{order_id}/items",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "product_id": product_id_2,
            "quantity": 3
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["quantity"] == 3


@pytest.mark.asyncio
async def test_delete_order_item_manager(client: AsyncClient):
    """Тест удаления позиции из заказа менеджером"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товары
    product_id = await create_test_product(client, admin_token, "ORD-DEL-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    # Создаем заказ
    create_response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [{"product_id": product_id, "quantity": 2}]
        }
    )
    
    order_id = create_response.json()["order_id"]
    
    # Получаем позиции
    items_response = await client.get(
        f"/api/v1/orders/{order_id}/items",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    item_id = items_response.json()[0]["order_item_id"]
    
    # Удаляем позицию
    delete_response = await client.delete(
        f"/api/v1/orders/{order_id}/items/{item_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert delete_response.status_code == 204
    
    # Проверяем что позиций нет
    items_response = await client.get(
        f"/api/v1/orders/{order_id}/items",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert len(items_response.json()) == 0


@pytest.mark.asyncio
async def test_orders_customer_sees_only_own(client: AsyncClient):
    """Тест что покупатель видит только свои заказы"""
    # Создаем двух покупателей
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "customer1@test.ru",
            "password": "password123",
            "full_name": "Customer 1"
        }
    )
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "customer2@test.ru",
            "password": "password123",
            "full_name": "Customer 2"
        }
    )
    
    token1 = (await client.post("/api/v1/auth/login", json={
        "email": "customer1@test.ru",
        "password": "password123"
    })).json()["access_token"]
    
    token2 = (await client.post("/api/v1/auth/login", json={
        "email": "customer2@test.ru",
        "password": "password123"
    })).json()["access_token"]
    
    admin_token = await get_admin_token(client)
    
    # Создаем товар
    product_id = await create_test_product(client, admin_token, "ORD-OWN-001")
    await setup_inventory(client, admin_token, product_id, 100)
    
    # Customer 1 создает заказ
    await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {token1}"},
        json={"items": [{"product_id": product_id, "quantity": 1}]}
    )
    
    # Customer 2 не должен видеть заказы Customer 1
    response = await client.get(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {token2}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0  # Своих заказов нет


@pytest.mark.asyncio
async def test_orders_unauthorized(client: AsyncClient):
    """Тест что операции недоступны без авторизации"""
    # GET
    response = await client.get("/api/v1/orders")
    assert response.status_code == 401
    
    # POST
    response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": 1, "quantity": 1}]}
    )
    assert response.status_code == 401
    
    # GET by ID
    response = await client.get("/api/v1/orders/1")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_order_inactive_product(client: AsyncClient):
    """Тест создания заказа с неактивным товаром"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем неактивный товар
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "sku": "ORD-INACT-001",
            "name": "Неактивный товар",
            "price": "100.00",
            "is_active": False
        }
    )
    product_id = response.json()["product_id"]
    await setup_inventory(client, admin_token, product_id, 100)
    
    # Пытаемся заказать
    response = await client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "items": [{"product_id": product_id, "quantity": 1}]
        }
    )
    
    assert response.status_code == 400
    assert "не активен" in response.json()["detail"]
