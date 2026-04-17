"""
Интеграционный тест для аутентификации.
Полностью тестирует пайплайн от HTTP запроса до ответа.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.routers.auth import router
from app.schemas.auth import LoginRequest


class TestAuthIntegration:
    """Интеграционные тесты аутентификации"""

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
    def mock_db(self):
        """Моковая БД сессия"""
        session = MagicMock()
        session.execute = AsyncMock()
        session.commit = AsyncMock()
        session.refresh = AsyncMock()
        session.close = AsyncMock()
        return session

    @pytest.fixture
    def mock_employee_in_db(self):
        """Моковый сотрудник из БД"""
        employee = MagicMock()
        employee.employee_id = 1
        employee.email = "admin@shopeasy.ru"
        employee.full_name = "Admin User"
        employee.role = "admin"
        return employee

    def test_login_employee_full_pipeline(self, client, mock_db, mock_employee_in_db):
        """
        Полный пайплайн входа сотрудника:
        1. HTTP POST /auth/login
        2. Router принимает запрос
        3. AuthService аутентифицирует
        4. Создаются токены
        5. Возвращается ответ с токенами
        """
        # Arrange - мокаем всё
        with patch('app.routers.auth.get_db', return_value=mock_db):
            with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
                with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                    # Настраиваем репозиторий сотрудников
                    mock_employee_repo = MagicMock()
                    mock_employee_repo_cls.return_value = mock_employee_repo
                    mock_employee_repo.get_by_email = AsyncMock(return_value=mock_employee_in_db)
                    
                    # Мокаем конфиг с сотрудником (в auth_service)
                    with patch('app.services.auth_service.config') as mock_config:
                        mock_config.get_employee_by_email.return_value = {
                            'email': 'admin@shopeasy.ru',
                            'password': 'admin123',  # Простой пароль для MVP
                            'role': 'admin'
                        }
                        
                        # Мокаем создание токенов
                        with patch('app.services.auth_service.AuthService.create_tokens') as mock_create_tokens:
                            mock_create_tokens.return_value = ('access_token_123', 'refresh_token_456')
                            
                            # Act - делаем HTTP запрос
                            response = client.post(
                                "/auth/login",
                                json={"email": "admin@shopeasy.ru", "password": "admin123"}
                            )
                            
                            # Assert - проверяем весь пайплайн
                            assert response.status_code == 200, f"Response: {response.json()}"
                            
                            data = response.json()
                            assert 'access_token' in data
                            assert 'refresh_token' in data
                            assert data['role'] == 'admin'
                            assert data['user_type'] == 'employee'
                            
                            # Проверяем что все методы были вызваны
                            mock_config.get_employee_by_email.assert_called_once_with('admin@shopeasy.ru')
                            mock_employee_repo.get_by_email.assert_called_once_with('admin@shopeasy.ru')
                            mock_create_tokens.assert_called_once()

    def test_login_employee_wrong_password(self, client, mock_db, mock_employee_in_db):
        """Тест с неверным паролем"""
        # Arrange
        with patch('app.routers.auth.get_db', return_value=mock_db):
            with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
                mock_customer_repo = MagicMock()
                mock_customer_repo_cls.return_value = mock_customer_repo
                mock_customer_repo.get_by_email = AsyncMock(return_value=None)  # Покупатель не найден
                
                with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                    mock_employee_repo = MagicMock()
                    mock_employee_repo_cls.return_value = mock_employee_repo
                    mock_employee_repo.get_by_email = AsyncMock(return_value=mock_employee_in_db)
                    
                    with patch('app.services.auth_service.config') as mock_config:
                        mock_config.get_employee_by_email.return_value = {
                            'email': 'admin@shopeasy.ru',
                            'password': 'admin123',
                            'role': 'admin'
                        }
                        
                        # Act - неверный пароль
                        response = client.post(
                            "/auth/login",
                            json={"email": "admin@shopeasy.ru", "password": "wrongpassword"}
                        )
                        
                        # Assert
                        assert response.status_code == 401
                        data = response.json()
                        assert 'detail' in data
                        assert "Неверный" in data['detail']

    def test_login_employee_not_in_config(self, client, mock_db):
        """Сотрудник не найден в конфиге"""
        # Arrange
        with patch('app.routers.auth.get_db', return_value=mock_db):
            with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
                mock_customer_repo = MagicMock()
                mock_customer_repo_cls.return_value = mock_customer_repo
                mock_customer_repo.get_by_email = AsyncMock(return_value=None)
                
                with patch('app.routers.auth.EmployeeRepository'):
                    with patch('app.services.auth_service.config') as mock_config:
                        mock_config.get_employee_by_email.return_value = None
                        
                        # Act
                        response = client.post(
                            "/auth/login",
                            json={"email": "unknown@shopeasy.ru", "password": "admin123"}
                        )
                        
                        # Assert
                        assert response.status_code == 401

    def test_login_employee_not_in_db(self, client, mock_db):
        """Сотрудник в конфиге есть, но в БД нет"""
        # Arrange
        with patch('app.routers.auth.get_db', return_value=mock_db):
            with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
                mock_customer_repo = MagicMock()
                mock_customer_repo_cls.return_value = mock_customer_repo
                mock_customer_repo.get_by_email = AsyncMock(return_value=None)
                
                with patch('app.routers.auth.EmployeeRepository') as mock_employee_repo_cls:
                    mock_employee_repo = MagicMock()
                    mock_employee_repo_cls.return_value = mock_employee_repo
                    mock_employee_repo.get_by_email = AsyncMock(return_value=None)  # Не найден в БД
                    
                    with patch('app.services.auth_service.config') as mock_config:
                        mock_config.get_employee_by_email.return_value = {
                            'email': 'admin@shopeasy.ru',
                            'password': 'admin123',
                            'role': 'admin'
                        }
                        
                        # Act
                        response = client.post(
                            "/auth/login",
                            json={"email": "admin@shopeasy.ru", "password": "admin123"}
                        )
                        
                        # Assert
                        assert response.status_code == 401

    def test_login_customer_full_pipeline(self, client, mock_db):
        """Полный пайплайн входа покупателя"""
        # Arrange
        mock_customer = MagicMock()
        mock_customer.customer_id = 1
        mock_customer.email = "customer@test.ru"
        mock_customer.full_name = "Test Customer"
        mock_customer.phone = "+7 (999) 123-45-67"
        mock_customer.password_hash = "$argon2id$test$hash"
        
        with patch('app.routers.auth.get_db', return_value=mock_db):
            with patch('app.routers.auth.CustomerRepository') as mock_customer_repo_cls:
                mock_customer_repo = MagicMock()
                mock_customer_repo_cls.return_value = mock_customer_repo
                mock_customer_repo.get_by_email = AsyncMock(return_value=mock_customer)
                
                with patch('app.routers.auth.EmployeeRepository'):
                    with patch('app.services.auth_service.config') as mock_config:
                        mock_config.get_employee_by_email.return_value = None  # Не сотрудник
                        
                        with patch('app.services.auth_service.verify_password') as mock_verify:
                            mock_verify.return_value = True
                            
                            with patch('app.services.auth_service.AuthService.create_tokens') as mock_create_tokens:
                                mock_create_tokens.return_value = ('access_token_123', 'refresh_token_456')
                                
                                # Act
                                response = client.post(
                                    "/auth/login",
                                    json={"email": "customer@test.ru", "password": "customer123"}
                                )
                                
                                # Assert
                                assert response.status_code == 200
                                data = response.json()
                                assert 'access_token' in data
                                assert data['role'] == 'customer'
                                assert data['user_type'] == 'customer'

    def test_login_invalid_email_format(self, client):
        """Некорректный формат email"""
        # Act
        response = client.post(
            "/auth/login",
            json={"email": "not-an-email", "password": "password123"}
        )
        
        # Assert
        assert response.status_code == 422  # Validation error

    def test_login_missing_fields(self, client):
        """Отсутствуют обязательные поля"""
        # Act
        response = client.post(
            "/auth/login",
            json={"email": "test@test.ru"}  # Нет пароля
        )
        
        # Assert
        assert response.status_code == 422


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
