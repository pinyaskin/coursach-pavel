"""
Интеграционные тесты для сотрудников (админка).
"""

import pytest
from httpx import AsyncClient
from datetime import date


async def get_admin_token(client: AsyncClient):
    """Получить токен администратора"""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@shopeasy.ru", "password": "admin123"}
    )
    return response.json()["access_token"]


async def get_manager_token(client: AsyncClient):
    """Получить токен менеджера"""
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@shopeasy.ru", "password": "manager123"}
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_get_employees_list(client: AsyncClient, admin_token: str):
    """Тест получения списка сотрудников"""
    response = await client.get(
        "/api/v1/employees?page=1&page_size=10",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_employee(client: AsyncClient, admin_token: str):
    """Тест создания сотрудника"""
    response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Тестовый Сотрудник",
            "role": "manager",
            "email": "test_employee@shopeasy.ru",
            "phone": "+79991234567",
            "department": "Отдел продаж",
            "hire_date": "2024-01-15"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["full_name"] == "Тестовый Сотрудник"
    assert data["role"] == "manager"
    assert data["email"] == "test_employee@shopeasy.ru"


@pytest.mark.asyncio
async def test_create_employee_duplicate_email(client: AsyncClient, admin_token: str):
    """Тест предотвращения дублирования email"""
    # Создаем первого сотрудника
    await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Сотрудник 1",
            "role": "manager",
            "email": "unique_email@shopeasy.ru"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    # Пытаемся создать второго с тем же email
    response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Сотрудник 2",
            "role": "manager",
            "email": "unique_email@shopeasy.ru"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_employee_by_id(client: AsyncClient, admin_token: str):
    """Тест получения сотрудника по ID"""
    # Создаем сотрудника
    create_response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Сотрудник для получения",
            "role": "manager",
            "email": "get_employee@shopeasy.ru"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    employee_id = create_response.json()["employee_id"]
    
    # Получаем сотрудника
    response = await client.get(
        f"/api/v1/employees/{employee_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["employee_id"] == employee_id


@pytest.mark.asyncio
async def test_update_employee(client: AsyncClient, admin_token: str):
    """Тест обновления сотрудника"""
    # Создаем сотрудника
    create_response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Сотрудник для обновления",
            "role": "manager",
            "email": "update_employee@shopeasy.ru"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    employee_id = create_response.json()["employee_id"]
    
    # Обновляем сотрудника
    response = await client.put(
        f"/api/v1/employees/{employee_id}",
        json={
            "full_name": "Обновленное Имя",
            "role": "admin",
            "department": "Новый отдел"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Обновленное Имя"
    assert data["role"] == "admin"
    assert data["department"] == "Новый отдел"


@pytest.mark.asyncio
async def test_update_employee_duplicate_email(client: AsyncClient, admin_token: str):
    """Тест предотвращения дублирования email при обновлении"""
    # Создаем двух сотрудников
    emp1 = await client.post(
        "/api/v1/employees",
        json={"full_name": "Сотрудник 1", "role": "manager", "email": "emp1@shopeasy.ru"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    emp2 = await client.post(
        "/api/v1/employees",
        json={"full_name": "Сотрудник 2", "role": "manager", "email": "emp2@shopeasy.ru"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    emp1_id = emp1.json()["employee_id"]
    emp2_id = emp2.json()["employee_id"]
    
    # Пытаемся изменить email второго сотрудника на email первого
    response = await client.put(
        f"/api/v1/employees/{emp2_id}",
        json={"email": "emp1@shopeasy.ru"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_delete_employee(client: AsyncClient, admin_token: str):
    """Тест удаления сотрудника"""
    # Создаем сотрудника
    create_response = await client.post(
        "/api/v1/employees",
        json={
            "full_name": "Сотрудник для удаления",
            "role": "manager",
            "email": "delete_employee@shopeasy.ru"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    employee_id = create_response.json()["employee_id"]
    
    # Удаляем сотрудника
    response = await client.delete(
        f"/api/v1/employees/{employee_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 204
    
    # Проверяем что сотрудник удален
    get_response = await client.get(
        f"/api/v1/employees/{employee_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_get_employee_not_found(client: AsyncClient, admin_token: str):
    """Тест получения несуществующего сотрудника"""
    response = await client.get(
        "/api/v1/employees/99999",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_employees_requires_admin(client: AsyncClient, manager_token: str):
    """Тест проверки прав доступа (требуется admin)"""
    # Менеджер не должен иметь доступ к списку сотрудников
    response = await client.get(
        "/api/v1/employees",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_employee_requires_admin(client: AsyncClient, manager_token: str):
    """Тест проверки прав доступа на создание (требуется admin)"""
    response = await client.post(
        "/api/v1/employees",
        json={"full_name": "Test", "role": "manager"},
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient):
    """Тест доступа без авторизации"""
    response = await client.get("/api/v1/employees")
    assert response.status_code == 401
