"""
Интеграционные тесты для отзывов.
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


async def create_order(client: AsyncClient, auth_token: str, product_id: int):
    """Создать заказ"""
    response = await client.post(
        "/api/v1/orders",
        json={"items": [{"product_id": product_id, "quantity": 1}]},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    return response.json()["order_id"]


@pytest.mark.asyncio
async def test_create_review_as_customer(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест создания отзыва покупателем"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV001")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Отличный товар!"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == product_id
    assert data["rating"] == 5
    assert data["review_text"] == "Отличный товар!"


@pytest.mark.asyncio
async def test_create_review_duplicate(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест предотвращения дублирования отзыва"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV002")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем первый отзыв
    await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Хорошо"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Пытаемся создать второй отзыв
    response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 4, "review_text": "Еще раз"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_review_without_purchase(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест запрета отзыва без покупки"""
    # Создаем товар но не заказываем
    product_id = await create_test_product(client, manager_token, "REV003")
    await setup_inventory(client, manager_token, product_id, 10)
    
    # Пытаемся создать отзыв
    response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Без покупки"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_review_as_author(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест обновления отзыва автором"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV004")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    create_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Старый текст"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    review_id = create_response.json()["review_id"]
    
    # Обновляем отзыв
    response = await client.put(
        f"/api/v1/reviews/{review_id}",
        json={"rating": 4, "review_text": "Новый текст"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 4
    assert data["review_text"] == "Новый текст"


@pytest.mark.asyncio
async def test_update_review_as_manager(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест обновления отзыва менеджером"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV005")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    create_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Текст"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    review_id = create_response.json()["review_id"]
    
    # Обновляем отзыв менеджером
    response = await client.put(
        f"/api/v1/reviews/{review_id}",
        json={"rating": 3},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 3


@pytest.mark.asyncio
async def test_delete_review_as_author(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест удаления отзыва автором"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV006")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    create_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Удалить"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    review_id = create_response.json()["review_id"]
    
    # Удаляем отзыв
    response = await client.delete(
        f"/api/v1/reviews/{review_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 204
    
    # Проверяем что отзыв удален
    get_response = await client.get(f"/api/v1/reviews/{review_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_review_as_manager(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест удаления отзыва менеджером"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV007")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    create_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Удалить менеджером"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    review_id = create_response.json()["review_id"]
    
    # Удаляем отзыв менеджером
    response = await client.delete(
        f"/api/v1/reviews/{review_id}",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_get_reviews_list(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест получения списка отзывов"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV008")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Тест"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Получаем список отзывов (публичный endpoint)
    response = await client.get(f"/api/v1/reviews?product_id={product_id}")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_get_review_by_id(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест получения отзыва по ID"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV009")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Создаем отзыв
    create_response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 5, "review_text": "Получить"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    review_id = create_response.json()["review_id"]
    
    # Получаем отзыв (публичный endpoint)
    response = await client.get(f"/api/v1/reviews/{review_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["review_id"] == review_id


@pytest.mark.asyncio
async def test_get_review_not_found(client: AsyncClient):
    """Тест получения несуществующего отзыва"""
    response = await client.get("/api/v1/reviews/99999")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invalid_rating(client: AsyncClient, manager_token: str, auth_token: str):
    """Тест с некорректным рейтингом"""
    # Создаем товар, остатки и заказ
    product_id = await create_test_product(client, manager_token, "REV010")
    await setup_inventory(client, manager_token, product_id, 10)
    await create_order(client, auth_token, product_id)
    
    # Пытаемся создать отзыв с некорректным рейтингом
    response = await client.post(
        f"/api/v1/reviews/products/{product_id}",
        json={"rating": 10, "review_text": "Некорректно"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 422
