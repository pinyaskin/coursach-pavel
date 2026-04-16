"""
Интеграционные тесты управления товарами.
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
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "product_tester@test.ru",
            "password": "password123",
            "full_name": "Product Tester"
        }
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "product_tester@test.ru",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_get_products_empty(client: AsyncClient):
    """Тест получения пустого списка товаров"""
    response = await client.get("/api/v1/products")
    
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_create_product_admin(client: AsyncClient):
    """Тест создания товара администратором"""
    token = await get_admin_token(client)
    
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "TEST-001",
            "name": "Тестовый товар",
            "description": "Описание товара",
            "price": "999.99",
            "weight": "1.5",
            "brand": "TestBrand",
            "is_active": True
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "TEST-001"
    assert data["name"] == "Тестовый товар"
    assert data["price"] == "999.99"
    assert "product_id" in data


@pytest.mark.asyncio
async def test_create_product_duplicate_sku(client: AsyncClient):
    """Тест создания товара с дублирующимся SKU"""
    token = await get_admin_token(client)
    
    # Создаем первый товар
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "DUP-001",
            "name": "Первый товар",
            "price": "100.00"
        }
    )
    
    # Пытаемся создать товар с таким же SKU
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "DUP-001",
            "name": "Второй товар",
            "price": "200.00"
        }
    )
    
    assert response.status_code == 400
    assert "SKU" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_product_by_id(client: AsyncClient):
    """Тест получения товара по ID"""
    token = await get_admin_token(client)
    
    # Создаем товар
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "GET-001",
            "name": "Товар для получения",
            "price": "150.00"
        }
    )
    
    product_id = create_response.json()["product_id"]
    
    # Получаем товар (публичный endpoint)
    response = await client.get(f"/api/v1/products/{product_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == product_id
    assert data["name"] == "Товар для получения"


@pytest.mark.asyncio
async def test_update_product(client: AsyncClient):
    """Тест обновления товара"""
    token = await get_admin_token(client)
    
    # Создаем товар
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "UPD-001",
            "name": "Старое название",
            "price": "100.00"
        }
    )
    
    product_id = create_response.json()["product_id"]
    
    # Обновляем товар
    update_response = await client.put(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Новое название",
            "price": "200.00"
        }
    )
    
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["name"] == "Новое название"
    assert data["price"] == "200.00"


@pytest.mark.asyncio
async def test_delete_product_admin(client: AsyncClient):
    """Тест удаления товара администратором"""
    token = await get_admin_token(client)
    
    # Создаем товар
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "sku": "DEL-001",
            "name": "Товар на удаление",
            "price": "50.00"
        }
    )
    
    product_id = create_response.json()["product_id"]
    
    # Удаляем товар
    delete_response = await client.delete(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert delete_response.status_code == 204
    
    # Проверяем что товар удален
    get_response = await client.get(f"/api/v1/products/{product_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_products_filter_by_brand(client: AsyncClient):
    """Тест фильтрации товаров по бренду"""
    token = await get_admin_token(client)
    
    # Создаем товары
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "BRAND-001", "name": "Товар 1", "price": "100.00", "brand": "BrandA"}
    )
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "BRAND-002", "name": "Товар 2", "price": "200.00", "brand": "BrandB"}
    )
    
    # Фильтруем по бренду BrandA
    response = await client.get("/api/v1/products?brand=BrandA")
    
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["brand"] == "BrandA"


@pytest.mark.asyncio
async def test_products_filter_by_price(client: AsyncClient):
    """Тест фильтрации товаров по цене"""
    token = await get_admin_token(client)
    
    # Создаем товары
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "PRICE-001", "name": "Дешевый товар", "price": "50.00"}
    )
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "PRICE-002", "name": "Дорогой товар", "price": "500.00"}
    )
    
    # Фильтруем по цене до 100
    response = await client.get("/api/v1/products?max_price=100")
    
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert Decimal(item["price"]) <= 100


@pytest.mark.asyncio
async def test_products_search(client: AsyncClient):
    """Тест поиска товаров"""
    token = await get_admin_token(client)
    
    # Создаем товары
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "SRCH-001", "name": "Смартфон XYZ", "description": "Хороший телефон", "price": "1000.00"}
    )
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "SRCH-002", "name": "Ноутбук ABC", "description": "Мощный компьютер", "price": "2000.00"}
    )
    
    # Ищем по слову "смартфон"
    response = await client.get("/api/v1/products?search=смартфон")
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_products_sort(client: AsyncClient):
    """Тест сортировки товаров"""
    token = await get_admin_token(client)
    
    # Создаем товары с разной ценой
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "SORT-001", "name": "Товар C", "price": "300.00"}
    )
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "SORT-002", "name": "Товар A", "price": "100.00"}
    )
    await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "SORT-003", "name": "Товар B", "price": "200.00"}
    )
    
    # Сортируем по цене возрастание
    response = await client.get("/api/v1/products?sort=price_asc")
    
    assert response.status_code == 200
    data = response.json()
    if len(data["items"]) >= 3:
        prices = [Decimal(item["price"]) for item in data["items"]]
        assert prices == sorted(prices)


@pytest.mark.asyncio
async def test_products_pagination(client: AsyncClient):
    """Тест пагинации товаров"""
    token = await get_admin_token(client)
    
    # Создаем 25 товаров
    for i in range(25):
        await client.post(
            "/api/v1/products",
            headers={"Authorization": f"Bearer {token}"},
            json={"sku": f"PAG-{i:03d}", "name": f"Товар {i}", "price": "100.00"}
        )
    
    # Получаем первую страницу
    response = await client.get("/api/v1/products?page=1&page_size=10")
    
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 10
    assert len(data["items"]) == 10
    assert data["total"] >= 25


@pytest.mark.asyncio
async def test_product_customer_forbidden_create(client: AsyncClient):
    """Тест что покупатель не может создавать товары"""
    customer_token = await get_customer_token(client)
    
    response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "sku": "CUST-001",
            "name": "Товар покупателя",
            "price": "100.00"
        }
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_product_customer_forbidden_update(client: AsyncClient):
    """Тест что покупатель не может обновлять товары"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар админом
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"sku": "CUST-UPD-001", "name": "Товар", "price": "100.00"}
    )
    
    product_id = create_response.json()["product_id"]
    
    # Пытаемся обновить покупателем
    response = await client.put(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"name": "Обновленное название"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_product_customer_forbidden_delete(client: AsyncClient):
    """Тест что покупатель не может удалять товары"""
    customer_token = await get_customer_token(client)
    admin_token = await get_admin_token(client)
    
    # Создаем товар админом
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"sku": "CUST-DEL-001", "name": "Товар", "price": "100.00"}
    )
    
    product_id = create_response.json()["product_id"]
    
    # Пытаемся удалить покупателем
    response = await client.delete(
        f"/api/v1/products/{product_id}",
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_products_unauthorized(client: AsyncClient):
    """Тест что CRUD операции недоступны без авторизации"""
    # POST
    response = await client.post(
        "/api/v1/products",
        json={"sku": "UNAUTH-001", "name": "Товар", "price": "100.00"}
    )
    assert response.status_code == 401
    
    # PUT
    response = await client.put("/api/v1/products/1")
    assert response.status_code == 401
    
    # DELETE
    response = await client.delete("/api/v1/products/1")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    """Тест получения несуществующего товара"""
    response = await client.get("/api/v1/products/99999")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_product_reviews(client: AsyncClient):
    """Тест получения отзывов о товаре"""
    token = await get_admin_token(client)
    
    # Создаем товар
    create_response = await client.post(
        "/api/v1/products",
        headers={"Authorization": f"Bearer {token}"},
        json={"sku": "REV-001", "name": "Товар с отзывами", "price": "100.00"}
    )
    
    product_id = create_response.json()["product_id"]
    
    # Получаем отзывы (публичный endpoint)
    response = await client.get(f"/api/v1/products/{product_id}/reviews")
    
    assert response.status_code == 200
    data = response.json()
    assert "reviews" in data
    assert "product_id" in data
