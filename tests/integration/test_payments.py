"""
Интеграционные тесты для платежей.
"""

import pytest
from httpx import AsyncClient


async def get_manager_token(client: AsyncClient):
    """Получить токен менеджера"""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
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
async def test_create_payment_as_customer(client: AsyncClient, auth_token: str):
    """Тест создания платежа покупателем"""
    # Создаем товар и остатки
    manager_token = await get_manager_token(client)
    product_id = await create_test_product(client, manager_token, "PAY001")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    # Создаем платеж
    response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["order_id"] == order_id
    assert data["payment_method"] == "card"
    assert data["payment_status"] == "pending"


@pytest.mark.asyncio
async def test_create_payment_duplicate(client: AsyncClient, auth_token: str):
    """Тест предотвращения дублирования платежа"""
    # Создаем товар и остатки
    manager_token = await get_manager_token(client)
    product_id = await create_test_product(client, manager_token, "PAY002")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    # Создаем первый платеж
    await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Пытаемся создать второй платеж
    response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "cash"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_confirm_payment_as_manager(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест подтверждения платежа менеджером"""
    # Создаем товар и остатки
    product_id = await create_test_product(client, manager_token, "PAY003")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ и платеж
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    payment_response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    payment_id = payment_response.json()["payment_id"]
    
    # Подтверждаем платеж
    response = await client.put(
        f"/api/v1/payments/{payment_id}/status",
        json={"payment_status": "success"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["payment_status"] == "success"


@pytest.mark.asyncio
async def test_refund_payment(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест возврата платежа"""
    # Создаем товар и остатки
    product_id = await create_test_product(client, manager_token, "PAY004")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ и платеж
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    payment_response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    payment_id = payment_response.json()["payment_id"]
    
    # Подтверждаем платеж
    await client.put(
        f"/api/v1/payments/{payment_id}/status",
        json={"payment_status": "success"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    # Возвращаем платеж
    response = await client.put(
        f"/api/v1/payments/{payment_id}/status",
        json={"payment_status": "refunded"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["payment_status"] == "refunded"


@pytest.mark.asyncio
async def test_get_payment_by_id(client: AsyncClient, auth_token: str):
    """Тест получения платежа по ID"""
    # Создаем товар и остатки
    manager_token = await get_manager_token(client)
    product_id = await create_test_product(client, manager_token, "PAY005")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ и платеж
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    payment_response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    payment_id = payment_response.json()["payment_id"]
    
    # Получаем платеж
    response = await client.get(
        f"/api/v1/payments/{payment_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["payment_id"] == payment_id


@pytest.mark.asyncio
async def test_get_payments_list(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест получения списка платежей"""
    # Создаем товар и остатки
    product_id = await create_test_product(client, manager_token, "PAY006")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ и платеж
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    response = await client.get(
        "/api/v1/payments?page=1&page_size=10",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_payment_unauthorized(client: AsyncClient):
    """Тест создания платежа без авторизации"""
    response = await client.post(
        "/api/v1/payments/orders/1",
        json={"payment_method": "card"}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_payment_status_unauthorized(client: AsyncClient):
    """Тест обновления статуса платежа без прав менеджера"""
    response = await client.put(
        "/api/v1/payments/1/status",
        json={"payment_status": "success"}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_payment_for_nonexistent_order(client: AsyncClient, auth_token: str):
    """Тест создания платежа для несуществующего заказа"""
    response = await client.post(
        "/api/v1/payments/orders/99999",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Возвращаем 400 или 404 в зависимости от реализации
    assert response.status_code in [400, 404]


@pytest.mark.asyncio
async def test_get_payment_not_found(client: AsyncClient, manager_token: str):
    """Тест получения несуществующего платежа"""
    response = await client.get(
        "/api/v1/payments/99999",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invalid_payment_status(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест с некорректным статусом платежа"""
    # Создаем товар и остатки
    product_id = await create_test_product(client, manager_token, "PAY007")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Создаем заказ и платеж
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    payment_response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    payment_id = payment_response.json()["payment_id"]
    
    # Пытаемся установить некорректный статус
    response = await client.put(
        f"/api/v1/payments/{payment_id}/status",
        json={"payment_status": "invalid_status"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 400
