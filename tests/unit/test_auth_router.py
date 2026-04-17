"""
Unit тесты для Auth Router
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.routers.auth import router
from app.schemas.auth import LoginRequest, RegisterRequest


class TestAuthRouter:
    """Тесты для Auth Router"""

    @pytest.fixture
    def app(self):
        """Создание тестового приложения"""
        test_app = FastAPI()
        test_app.include_router(router)
        return test_app

    @pytest.fixture
    def client(self, app):
        """Тестовый клиент"""
        return TestClient(app)

    @pytest.fixture
    def mock_db_session(self):
        """Моковая сессия БД"""
        session = MagicMock()
        session.execute = AsyncMock()
        session.commit = AsyncMock()
        session.refresh = AsyncMock()
        session.close = AsyncMock()
        return session

    @pytest.fixture
    def mock_auth_service(self):
        """Моковый AuthService"""
        service = MagicMock()
        service.authenticate = AsyncMock()
        service.create_tokens = MagicMock()
        return service

    def test_login_employee_success(self, client, mock_auth_service):
        """Успешный вход сотрудника"""
        # Arrange
        with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
            with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                with patch('app.routers.auth.AuthService', return_value=mock_auth_service):
                    # Настраиваем успешную аутентификацию
                    mock_auth_service.authenticate.return_value = {
                        'email': 'admin@shopeasy.ru',
                        'role': 'admin',
                        'user_type': 'employee'
                    }
                    mock_auth_service.create_tokens.return_value = ('access_token', 'refresh_token')
                    
                    # Act
                    response = client.post(
                        "/auth/login",
                        json={"email": "admin@shopeasy.ru", "password": "admin123"}
                    )
                    
                    # Assert
                    assert response.status_code == 200
                    data = response.json()
                    assert data['access_token'] == 'access_token'
                    assert data['refresh_token'] == 'refresh_token'
                    assert data['role'] == 'admin'
                    assert data['user_type'] == 'employee'
                    
                    mock_auth_service.authenticate.assert_called_once_with(
                        'admin@shopeasy.ru', 'admin123'
                    )

    def test_login_customer_success(self, client, mock_auth_service):
        """Успешный вход покупателя"""
        # Arrange
        with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
            with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                with patch('app.routers.auth.AuthService', return_value=mock_auth_service):
                    # Настраиваем успешную аутентификацию
                    mock_auth_service.authenticate.return_value = {
                        'email': 'customer@test.ru',
                        'role': 'customer',
                        'user_type': 'customer'
                    }
                    mock_auth_service.create_tokens.return_value = ('access_token', 'refresh_token')
                    
                    # Act
                    response = client.post(
                        "/auth/login",
                        json={"email": "customer@test.ru", "password": "customer123"}
                    )
                    
                    # Assert
                    assert response.status_code == 200
                    data = response.json()
                    assert data['role'] == 'customer'
                    assert data['user_type'] == 'customer'

    def test_login_invalid_credentials(self, client, mock_auth_service):
        """Неверные учётные данные"""
        # Arrange
        with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
            with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                with patch('app.routers.auth.AuthService', return_value=mock_auth_service):
                    # Настраиваем неудачную аутентификацию
                    mock_auth_service.authenticate.return_value = None
                    
                    # Act
                    response = client.post(
                        "/auth/login",
                        json={"email": "unknown@test.ru", "password": "wrongpassword"}
                    )
                    
                    # Assert
                    assert response.status_code == 401
                    data = response.json()
                    assert data['detail'] == "Неверный email или пароль"

    def test_login_empty_email(self, client):
        """Пустой email"""
        # Act
        response = client.post(
            "/auth/login",
            json={"email": "", "password": "password123"}
        )
        
        # Assert
        assert response.status_code == 422  # Validation error

    def test_login_empty_password(self, client):
        """Пустой пароль"""
        # Act - пустой пароль проходит валидацию Pydantic (нет min_length)
        # Но сервис должен отклонить
        response = client.post(
            "/auth/login",
            json={"email": "test@test.ru", "password": ""}
        )
        
        # Assert - 401 так как пароль пустой и не совпадёт с хешем
        assert response.status_code == 401

    def test_login_missing_fields(self, client):
        """Отсутствуют обязательные поля"""
        # Act
        response = client.post(
            "/auth/login",
            json={}
        )
        
        # Assert
        assert response.status_code == 422

    def test_register_success(self, client):
        """Успешная регистрация"""
        # Arrange
        mock_customer = MagicMock()
        mock_customer.customer_id = 1
        mock_customer.email = "newuser@test.ru"
        mock_customer.full_name = "New User"
        mock_customer.phone = "+7 (999) 123-45-67"  # Строка, не MagicMock
        
        with patch('app.routers.auth.CustomerRepository') as mock_repo_cls:
            mock_repo = MagicMock()
            mock_repo_cls.return_value = mock_repo
            
            with patch('app.routers.auth.CustomerService') as mock_service_cls:
                mock_service = MagicMock()
                mock_service_cls.return_value = mock_service
                mock_service.register = AsyncMock(return_value=mock_customer)
                
                # Act
                response = client.post(
                    "/auth/register",
                    json={
                        "email": "newuser@test.ru",
                        "password": "password123",  # Минимум 8 символов
                        "full_name": "New User"
                    }
                )
                
                # Assert
                assert response.status_code == 200
                data = response.json()
                assert data['customer_id'] == 1
                assert data['email'] == 'newuser@test.ru'

    def test_register_weak_password(self, client):
        """Слабый пароль"""
        # Arrange
        with patch('app.routers.auth.CustomerRepository') as mock_repo_cls:
            mock_repo = MagicMock()
            mock_repo_cls.return_value = mock_repo
            
            with patch('app.routers.auth.CustomerService') as mock_service_cls:
                mock_service = MagicMock()
                mock_service_cls.return_value = mock_service
                
                # Pydantic валидация отклоняет короткие пароли
                # Act
                response = client.post(
                    "/auth/register",
                    json={
                        "email": "newuser@test.ru",
                        "password": "123",  # Меньше 8 символов
                        "full_name": "New User"
                    }
                )
                
                # Assert - Pydantic отклоняет на уровне валидации
                assert response.status_code == 422

    def test_register_email_exists(self, client):
        """Email уже существует"""
        # Arrange
        with patch('app.routers.auth.CustomerRepository') as mock_repo_cls:
            mock_repo = MagicMock()
            mock_repo_cls.return_value = mock_repo

            with patch('app.routers.auth.CustomerService') as mock_service_cls:
                mock_service = MagicMock()
                mock_service_cls.return_value = mock_service

                # ValueError при существующем email
                mock_service.register = AsyncMock(
                    side_effect=ValueError("Email already exists")
                )

                # Act
                response = client.post(
                    "/auth/register",
                    json={
                        "email": "existing@test.ru",
                        "password": "password123",
                        "full_name": "Existing User"
                    }
                )

                # Assert
                assert response.status_code == 400
                data = response.json()
                assert "Email already exists" in data['detail']

    def test_register_invalid_email(self, client):
        """Некорректный email"""
        # Act
        response = client.post(
            "/auth/register",
            json={
                "email": "invalid-email",
                "password": "password123",
                "full_name": "New User"
            }
        )
        
        # Assert
        assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
