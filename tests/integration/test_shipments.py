"""
Интеграционные тесты для отгрузок.
"""

import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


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


async def create_order(client: AsyncClient, auth_token: str, product_id: int):
    """Создать заказ"""
    response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    return response.json()["order_id"]


@pytest.mark.asyncio
async def test_create_shipment_as_manager(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест создания отгрузки менеджером"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP001")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={
            "carrier": "DHL",
            "tracking_number": "1234567890",
            "estimated_delivery": (datetime.now() + timedelta(days=5)).isoformat()
        },
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["order_id"] == order_id
    assert data["carrier"] == "DHL"
    assert data["tracking_number"] == "1234567890"
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_create_shipment_duplicate(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест предотвращения дублирования отгрузки"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP002")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем первую отгрузку
    await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    # Пытаемся создать вторую отгрузку
    response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "FedEx"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_update_shipment(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест обновления отгрузки"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP003")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    create_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    shipment_id = create_response.json()["shipment_id"]
    
    # Обновляем отгрузку
    response = await client.put(
        f"/api/v1/shipments/{shipment_id}",
        json={"carrier": "FedEx", "tracking_number": "NEW123"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["carrier"] == "FedEx"
    assert data["tracking_number"] == "NEW123"


@pytest.mark.asyncio
async def test_update_shipment_status(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест обновления статуса отгрузки"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP004")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    create_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    shipment_id = create_response.json()["shipment_id"]
    
    # Обновляем статус на shipped
    response = await client.put(
        f"/api/v1/shipments/{shipment_id}/status",
        json={"status": "shipped"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "shipped"


@pytest.mark.asyncio
async def test_update_shipment_status_to_delivered(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест обновления статуса отгрузки до delivered"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP005")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    create_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    shipment_id = create_response.json()["shipment_id"]
    
    # Обновляем статус на delivered
    response = await client.put(
        f"/api/v1/shipments/{shipment_id}/status",
        json={"status": "delivered"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "delivered"
    assert data["actual_delivery"] is not None


@pytest.mark.asyncio
async def test_get_shipment_by_id(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест получения отгрузки по ID"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP006")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    create_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    shipment_id = create_response.json()["shipment_id"]
    
    # Получаем отгрузку
    response = await client.get(
        f"/api/v1/shipments/{shipment_id}",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["shipment_id"] == shipment_id


@pytest.mark.asyncio
async def test_get_shipments_list(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест получения списка отгрузок"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP007")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    response = await client.get(
        "/api/v1/shipments?page=1&page_size=10",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_shipment_unauthorized(client: AsyncClient):
    """Тест создания отгрузки без авторизации"""
    response = await client.post(
        "/api/v1/shipments/orders/1",
        json={"carrier": "DHL"}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_shipment_unauthorized(client: AsyncClient):
    """Тест обновления отгрузки без авторизации"""
    response = await client.put(
        "/api/v1/shipments/1",
        json={"carrier": "DHL"}
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_shipment_not_found(client: AsyncClient, manager_token: str):
    """Тест получения несуществующей отгрузки"""
    response = await client.get(
        "/api/v1/shipments/99999",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invalid_shipment_status(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест с некорректным статусом отгрузки"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "SHIP008")
    await setup_inventory(client, manager_token, product_id, 10)
    order_id = await create_order(client, auth_token, product_id)
    
    # Создаем отгрузку
    create_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={"carrier": "DHL"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    shipment_id = create_response.json()["shipment_id"]
    
    # Пытаемся установить некорректный статус
    response = await client.put(
        f"/api/v1/shipments/{shipment_id}/status",
        json={"status": "invalid_status"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 400
