"""
Интеграционные тесты управления складскими остатками.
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
            "email": "inventory_tester@test.ru",
            "password": "password123",
            "full_name": "Inventory Tester"
        }
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "inventory_tester@test.ru",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


async def create_test_product(client: AsyncClient, token: str, sku: str = "INV-TEST-001"):
    """Создать тестовый товар"""
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": sku,
            "name": "Тестовый товар для инвентаря",
            "price": "100.00"
        }
    )
    return response.json()["product_id"]


@pytest.mark.asyncio
async def test_get_inventory_empty(client: AsyncClient):
    """Тест получения пустого списка остатков"""
    token = await get_admin_token(client)
    
    response = await client.get(
        "/api/v1/inventory",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_product_inventory_zero(client: AsyncClient):
    """Тест получения нулевого остатка товара"""
    token = await get_admin_token(client)
    
    # Создаем товар
    product_id = await create_test_product(client, token, "INV-ZERO-001")
    
    # Получаем остаток
    response = await client.get(
        f"/api/v1/inventory/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == product_id
    assert data["quantity"] == 0


@pytest.mark.asyncio
async def test_update_inventory(client: AsyncClient):
    """Тест обновления остатков"""
    token = await get_admin_token(client)
    
    # Создаем товар
    product_id = await create_test_product(client, token, "INV-UPD-001")
    
    # Обновляем остаток
    response = await client.put(
        f"/api/v1/inventory/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "quantity": 50,
            "warehouse_location": "Склад А, секция 1"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 50
    assert data["warehouse_location"] == "Склад А, секция 1"


@pytest.mark.asyncio
async def test_create_inventory_log_income(client: AsyncClient):
    """Тест записи прихода в журнал"""
    token = await get_admin_token(client)
    
    # Создаем товар
    product_id = await create_test_product(client, token, "INV-LOG-INC-001")
    
    # Записываем приход
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "income",
            "quantity_change": 100,
            "reference": "Накладная №123"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == product_id
    assert data["change_type"] == "income"
    assert data["quantity_change"] == 100
    assert data["reference"] == "Накладная №123"
    
    # Проверяем что остаток обновился
    inv_response = await client.get(
        f"/api/v1/inventory/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    inv_data = inv_response.json()
    assert inv_data["quantity"] == 100


@pytest.mark.asyncio
async def test_create_inventory_log_expense(client: AsyncClient):
    """Тест записи расхода в журнал"""
    token = await get_admin_token(client)
    
    # Создаем товар с остатком
    product_id = await create_test_product(client, token, "INV-LOG-EXP-001")
    
    # Сначала делаем приход
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "income",
            "quantity_change": 100
        }
    )
    
    # Теперь расход
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "expense",
            "quantity_change": -30,
            "reference": "Заказ №456"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["change_type"] == "expense"
    assert data["quantity_change"] == -30
    
    # Проверяем остаток
    inv_response = await client.get(
        f"/api/v1/inventory/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    inv_data = inv_response.json()
    assert inv_data["quantity"] == 70


@pytest.mark.asyncio
async def test_create_inventory_log_adjustment(client: AsyncClient):
    """Тест записи инвентаризационной корректировки"""
    token = await get_admin_token(client)
    
    # Создаем товар
    product_id = await create_test_product(client, token, "INV-LOG-ADJ-001")
    
    # Записываем корректировку
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "adjustment",
            "quantity_change": -5,
            "reference": "Инвентаризация №789"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["change_type"] == "adjustment"


@pytest.mark.asyncio
async def test_get_inventory_logs(client: AsyncClient):
    """Тест получения журнала движений"""
    token = await get_admin_token(client)
    
    # Создаем товар и делаем несколько записей
    product_id = await create_test_product(client, token, "INV-LOGS-001")
    
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "income",
            "quantity_change": 50
        }
    )
    
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "expense",
            "quantity_change": -10
        }
    )
    
    # Получаем журнал
    response = await client.get(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    assert len(data["items"]) >= 2


@pytest.mark.asyncio
async def test_get_inventory_logs_by_product(client: AsyncClient):
    """Тест фильтрации журнала по товару"""
    token = await get_admin_token(client)
    
    # Создаем два товара
    product_id_1 = await create_test_product(client, token, "INV-LOG-FILT-001")
    product_id_2 = await create_test_product(client, token, "INV-LOG-FILT-002")
    
    # Делаем записи для первого товара
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id_1,
            "change_type": "income",
            "quantity_change": 100
        }
    )
    
    # Делаем записи для второго товара
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id_2,
            "change_type": "income",
            "quantity_change": 200
        }
    )
    
    # Фильтруем по первому товару
    response = await client.get(
        f"/api/v1/inventory/logs?product_id={product_id_1}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["product_id"] == product_id_1


@pytest.mark.asyncio
async def test_get_inventory_logs_by_type(client: AsyncClient):
    """Тест фильтрации журнала по типу операции"""
    token = await get_admin_token(client)
    
    product_id = await create_test_product(client, token, "INV-LOG-TYPE-001")
    
    # Делаем записи разных типов
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "income",
            "quantity_change": 100
        }
    )
    
    await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "expense",
            "quantity_change": -20
        }
    )
    
    # Фильтруем по типу income
    response = await client.get(
        "/api/v1/inventory/logs?change_type=income",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["change_type"] == "income"


@pytest.mark.asyncio
async def test_inventory_log_invalid_type(client: AsyncClient):
    """Тест записи с неверным типом операции"""
    token = await get_admin_token(client)
    
    product_id = await create_test_product(client, token, "INV-LOG-INV-001")
    
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "change_type": "invalid_type",
            "quantity_change": 10
        }
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_inventory_log_product_not_found(client: AsyncClient):
    """Тест записи для несуществующего товара"""
    token = await get_admin_token(client)
    
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": 99999,
            "change_type": "income",
            "quantity_change": 10
        }
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_inventory_customer_forbidden(client: AsyncClient):
    """Тест что покупатель не может управлять остатками"""
    customer_token = await get_customer_token(client)
    
    # GET все остатки
    response = await client.get(
        "/api/v1/inventory",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert response.status_code == 403
    
    # GET остаток товара
    response = await client.get(
        "/api/v1/inventory/1",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert response.status_code == 403
    
    # PUT обновление
    response = await client.put(
        "/api/v1/inventory/1",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"quantity": 100}
    )
    assert response.status_code == 403
    
    # POST запись в журнал
    response = await client.post(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "product_id": 1,
            "change_type": "income",
            "quantity_change": 10
        }
    )
    assert response.status_code == 403
    
    # GET журнал
    response = await client.get(
        "/api/v1/inventory/logs",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_inventory_unauthorized(client: AsyncClient):
    """Тест что операции недоступны без авторизации"""
    # GET
    response = await client.get("/api/v1/inventory")
    assert response.status_code == 401
    
    # GET by ID
    response = await client.get("/api/v1/inventory/1")
    assert response.status_code == 401
    
    # PUT
    response = await client.put("/api/v1/inventory/1")
    assert response.status_code == 401
    
    # POST log
    response = await client.post(
        "/api/v1/inventory/logs",
        json={
            "product_id": 1,
            "change_type": "income",
            "quantity_change": 10
        }
    )
    assert response.status_code == 401
    
    # GET logs
    response = await client.get("/api/v1/inventory/logs")
    assert response.status_code == 401
