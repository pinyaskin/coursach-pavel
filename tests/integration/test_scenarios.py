"""
E2E интеграционные сценарии для ShopEasy.
Проверяет полный цикл использования системы.
"""

import pytest
from httpx import AsyncClient
from datetime import datetime


@pytest.mark.asyncio
async def test_scenario_1_customer_purchase_flow(client: AsyncClient):
    """
    Сценарий 1: Полный цикл покупки покупателем.
    
    1. Регистрация покупателя
    2. Вход в систему
    3. Поиск товара
    4. Создание заказа
    5. Оплата заказа
    6. Проверка статуса заказа
    """
    import time
    timestamp = time.time()
    
    # 1. Регистрация покупателя
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": f"e2e_customer_{timestamp}@test.ru",
            "password": "password123",
            "full_name": "E2E Customer",
            "phone": "+79990000001"
        }
    )
    assert register_response.status_code in [200, 201]
    
    # 2. Вход в систему
    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": f"e2e_customer_{timestamp}@test.ru", "password": "password123"}
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    
    # 3. Создание товара (менеджером) и остатков
    manager_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
    )
    manager_token = manager_login.json()["access_token"]
    
    product_response = await client.post(
        "/api/v1/products",
        json={
            "sku": f"E2E-PRODUCT-{timestamp}",
            "name": "E2E Тестовый товар",
            "price": "999.99"
        },
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    product_id = product_response.json()["product_id"]
    
    # Добавляем остатки
    await client.put(
        f"/api/v1/inventory/{product_id}",
        json={"quantity": 100},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    # 4. Создание заказа
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert order_response.status_code == 201
    order_id = order_response.json()["order_id"]
    
    # Получаем детали заказа для проверки статуса
    order_detail = await client.get(
        f"/api/v1/orders/{order_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert order_detail.json()["order_status"] == "pending"
    
    # 5. Оплата заказа
    payment_response = await client.post(
        f"/api/v1/payments/orders/{order_id}",
        json={"payment_method": "card"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert payment_response.status_code == 201
    payment_id = payment_response.json()["payment_id"]
    
    # Подтверждаем платеж (менеджером)
    confirm_response = await client.put(
        f"/api/v1/payments/{payment_id}/status",
        json={"payment_status": "success"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert confirm_response.status_code == 200
    assert confirm_response.json()["payment_status"] == "success"
    
    # 6. Проверка статуса заказа (должен стать paid)
    order_status_response = await client.get(
        f"/api/v1/orders/{order_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert order_status_response.status_code == 200
    assert order_status_response.json()["order_status"] == "paid"


@pytest.mark.asyncio
async def test_scenario_2_manager_order_management(client: AsyncClient):
    """
    Сценарий 2: Управление заказами менеджером.
    
    1. Вход менеджера
    2. Получение списка заказов
    3. Создание заказа (через покупателя)
    4. Создание отгрузки
    5. Обновление статуса отгрузки
    """
    import time
    timestamp = time.time()
    
    # 1. Вход менеджера
    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
    )
    assert login_response.status_code == 200
    manager_token = login_response.json()["access_token"]
    
    # 2. Создаем покупателя и заказ для тестирования
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": f"e2e_customer2_{timestamp}@test.ru",
            "password": "password123",
            "full_name": "E2E Customer 2"
        }
    )
    
    customer_login = await client.post(
        "/api/v1/auth/login",
        json={"email": f"e2e_customer2_{timestamp}@test.ru", "password": "password123"}
    )
    customer_token = customer_login.json()["access_token"]
    
    # Создаем товар
    product_response = await client.post(
        "/api/v1/products",
        json={
            "sku": f"E2E-PRODUCT-002-{timestamp}",
            "name": "E2E Тестовый товар 2",
            "price": "499.99"
        },
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    product_id = product_response.json()["product_id"]
    
    # Добавляем остатки
    await client.put(
        f"/api/v1/inventory/{product_id}",
        json={"quantity": 50},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    # Создаем заказ
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 2}]},
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    order_id = order_response.json()["order_id"]
    
    # 3. Получение списка заказов
    orders_response = await client.get(
        "/api/v1/orders?page=1&page_size=10",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert orders_response.status_code == 200
    orders = orders_response.json()
    
    # 4. Создаем отгрузку
    shipment_response = await client.post(
        f"/api/v1/shipments/orders/{order_id}",
        json={
            "carrier": "E2E Delivery",
            "tracking_number": "E2E-TRACK-002"
        },
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert shipment_response.status_code == 201
    shipment_id = shipment_response.json()["shipment_id"]
    
    # 5. Обновляем статус отгрузки
    status_response = await client.put(
        f"/api/v1/shipments/{shipment_id}/status",
        json={"status": "shipped"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "shipped"


@pytest.mark.asyncio
async def test_scenario_3_admin_employee_management(client: AsyncClient):
    """
    Сценарий 3: Управление сотрудниками администратором.
    
    1. Вход администратора
    2. Создание нового сотрудника
    3. Обновление данных сотрудника
    4. Получение списка сотрудников
    5. Удаление сотрудника
    """
    # 1. Вход администратора
    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@shopeasy.ru", "password": "admin123"}
    )
    assert login_response.status_code == 200
    admin_token = login_response.json()["access_token"]
    
    # 2. Создание сотрудника
    create_response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "E2E Тестовый Сотрудник",
            "role": "manager",
            "email": f"e2e_employee_{datetime.now().timestamp()}@shopeasy.ru",
            "department": "E2E Отдел"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert create_response.status_code == 201
    employee_id = create_response.json()["employee_id"]
    
    # 3. Обновление сотрудника
    update_response = await client.put(
        f"/api/v1/employees/{employee_id}",
        json={
            "full_name": "E2E Обновленный Сотрудник",
            "role": "admin"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["full_name"] == "E2E Обновленный Сотрудник"
    assert update_response.json()["role"] == "admin"
    
    # 4. Получение списка сотрудников
    list_response = await client.get(
        "/api/v1/employees?page=1&page_size=10",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert list_response.status_code == 200
    employees = list_response.json()
    assert len(employees) >= 1
    
    # 5. Удаление сотрудника
    delete_response = await client.delete(
        f"/api/v1/employees/{employee_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert delete_response.status_code == 204
    
    # Проверяем что удален
    get_response = await client.get(
        f"/api/v1/employees/{employee_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_scenario_4_product_review_flow(client: AsyncClient):
    """
    Сценарий 4: Покупка товара и оставление отзыва.
    
    1. Регистрация покупателя
    2. Создание товара и остатков (менеджером)
    3. Создание заказа
    4. Получение товара и оставление отзыва
    5. Проверка отзыва
    """
    # 1. Регистрация покупателя
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "review_customer@test.ru",
            "password": "password123",
            "full_name": "Review Customer"
        }
    )
    
    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "review_customer@test.ru", "password": "password123"}
    )
    customer_token = login_response.json()["access_token"]
    
    # 2. Создание товара (менеджером)
    manager_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
    )
    manager_token = manager_login.json()["access_token"]
    
    product_response = await client.post(
        "/api/v1/products",
        json={
            "sku": "E2E-REVIEW-PRODUCT",
            "name": "E2E Товар для отзыва",
            "price": "1999.99"
        },
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    product_id = product_response.json()["product_id"]
    
    # Добавляем остатки
    await client.put(
        f"/api/v1/inventory/{product_id}",
        json={"quantity": 10},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    # 3. Создание заказа
    order_response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert order_response.status_code == 201
    
    # 4. Оставление отзыва
    review_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={
            "rating": 5,
            "review_text": "Отличный товар! Рекомендую к покупке."
        },
        headers={"Authorization": f"Bearer {customer_token}"}
    )
    assert review_response.status_code == 201
    review_id = review_response.json()["review_id"]
    assert review_response.json()["rating"] == 5
    
    # 5. Проверка отзыва (публичный доступ)
    get_review_response = await client.get(f"/api/v1/reviews/{review_id}")
    assert get_review_response.status_code == 200
    assert get_review_response.json()["review_text"] == "Отличный товар! Рекомендую к покупке."
    
    # Получение списка отзывов о товаре
    list_reviews_response = await client.get(f"/api/v1/reviews?product_id={product_id}")
    assert list_reviews_response.status_code == 200
    reviews = list_reviews_response.json()
    assert len(reviews) >= 1
