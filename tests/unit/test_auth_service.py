"""
Unit тесты для AuthService
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import date

from app.services.auth_service import AuthService
from app.repositories.customer_repo import CustomerRepository
from app.repositories.employee_repo import EmployeeRepository


class TestAuthService:
    """Тесты для AuthService"""

    @pytest.fixture
    def mock_customer_repo(self):
        """Моковый репозиторий покупателей"""
        repo = MagicMock(spec=CustomerRepository)
        return repo

    @pytest.fixture
    def mock_employee_repo(self):
        """Моковый репозиторий сотрудников"""
        repo = MagicMock(spec=EmployeeRepository)
        return repo

    @pytest.fixture
    def auth_service(self, mock_customer_repo, mock_employee_repo):
        """Создание AuthService с моковыми репозиториями"""
        return AuthService(mock_customer_repo, mock_employee_repo)

    @pytest.mark.asyncio
    async def test_authenticate_employee_success(self, auth_service, mock_employee_repo):
        """Успешная аутентификация сотрудника"""
        # Arrange
        email = "admin@shopeasy.ru"
        password = "admin123"
        
        # Моковый сотрудник из конфига
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = {
                'email': email,
                'password_hash': '$argon2id$v=19$m=65536,t=3,p=4$test$hash',
                'role': 'admin'
            }
            
            # Моковый сотрудник из БД
            mock_employee = MagicMock()
            mock_employee.email = email
            mock_employee.full_name = "Admin User"
            mock_employee.role = "admin"
            mock_employee_repo.get_by_email = AsyncMock(return_value=mock_employee)
            
            # Мокаем verify_password
            with patch('app.services.auth_service.verify_password') as mock_verify:
                mock_verify.return_value = True
                
                # Act
                result = await auth_service.authenticate_employee(email, password)
                
                # Assert
                assert result is not None
                assert result['email'] == email
                assert result['role'] == 'admin'
                assert result['user_type'] == 'employee'
                
                # Проверяем вызовы
                mock_config.get_employee_by_email.assert_called_once_with(email)
                mock_verify.assert_called_once_with(password, '$argon2id$v=19$m=65536,t=3,p=4$test$hash')
                mock_employee_repo.get_by_email.assert_called_once_with(email)

    @pytest.mark.asyncio
    async def test_authenticate_employee_not_in_config(self, auth_service):
        """Сотрудник не найден в конфиге"""
        # Arrange
        email = "unknown@shopeasy.ru"
        password = "password123"
        
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = None
            
            # Act
            result = await auth_service.authenticate_employee(email, password)
            
            # Assert
            assert result is None
            mock_config.get_employee_by_email.assert_called_once_with(email)

    @pytest.mark.asyncio
    async def test_authenticate_employee_wrong_password(self, auth_service):
        """Неверный пароль сотрудника"""
        # Arrange
        email = "admin@shopeasy.ru"
        password = "wrongpassword"
        
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = {
                'email': email,
                'password_hash': '$argon2id$test$hash',
                'role': 'admin'
            }
            
            with patch('app.services.auth_service.verify_password') as mock_verify:
                mock_verify.return_value = False
                
                # Act
                result = await auth_service.authenticate_employee(email, password)
                
                # Assert
                assert result is None
                mock_verify.assert_called_once()

    @pytest.mark.asyncio
    async def test_authenticate_employee_not_in_db(self, auth_service, mock_employee_repo):
        """Сотрудник в конфиге есть, но в БД нет"""
        # Arrange
        email = "admin@shopeasy.ru"
        password = "admin123"
        
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = {
                'email': email,
                'password_hash': '$argon2id$test$hash',
                'role': 'admin'
            }
            
            with patch('app.services.auth_service.verify_password') as mock_verify:
                mock_verify.return_value = True
                mock_employee_repo.get_by_email = AsyncMock(return_value=None)
                
                # Act
                result = await auth_service.authenticate_employee(email, password)
                
                # Assert
                assert result is None
                mock_employee_repo.get_by_email.assert_called_once_with(email)

    @pytest.mark.asyncio
    async def test_authenticate_customer_success(self, auth_service, mock_customer_repo):
        """Успешная аутентификация покупателя"""
        # Arrange
        email = "customer@test.ru"
        password = "customer123"
        
        # Моковый покупатель
        mock_customer = MagicMock()
        mock_customer.email = email
        mock_customer.password_hash = '$argon2id$test$hash'
        mock_customer_repo.get_by_email = AsyncMock(return_value=mock_customer)
        
        with patch('app.services.auth_service.verify_password') as mock_verify:
            mock_verify.return_value = True
            
            # Act
            result = await auth_service.authenticate_customer(email, password)
            
            # Assert
            assert result is not None
            assert result['email'] == email
            assert result['role'] == 'customer'
            assert result['user_type'] == 'customer'
            
            mock_customer_repo.get_by_email.assert_called_once_with(email)
            mock_verify.assert_called_once_with(password, '$argon2id$test$hash')

    @pytest.mark.asyncio
    async def test_authenticate_customer_not_found(self, auth_service, mock_customer_repo):
        """Покупатель не найден"""
        # Arrange
        email = "unknown@test.ru"
        password = "password123"
        
        mock_customer_repo.get_by_email = AsyncMock(return_value=None)
        
        # Act
        result = await auth_service.authenticate_customer(email, password)
        
        # Assert
        assert result is None
        mock_customer_repo.get_by_email.assert_called_once_with(email)

    @pytest.mark.asyncio
    async def test_authenticate_customer_wrong_password(self, auth_service, mock_customer_repo):
        """Неверный пароль покупателя"""
        # Arrange
        email = "customer@test.ru"
        password = "wrongpassword"
        
        mock_customer = MagicMock()
        mock_customer.email = email
        mock_customer.password_hash = '$argon2id$test$hash'
        mock_customer_repo.get_by_email = AsyncMock(return_value=mock_customer)
        
        with patch('app.services.auth_service.verify_password') as mock_verify:
            mock_verify.return_value = False
            
            # Act
            result = await auth_service.authenticate_customer(email, password)
            
            # Assert
            assert result is None
            mock_verify.assert_called_once()

    @pytest.mark.asyncio
    async def test_authenticate_universal_employee(self, auth_service, mock_employee_repo):
        """Универсальная аутентификация - сотрудник"""
        # Arrange
        email = "admin@shopeasy.ru"
        password = "admin123"
        
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = {
                'email': email,
                'password_hash': '$argon2id$test$hash',
                'role': 'admin'
            }
            
            mock_employee = MagicMock()
            mock_employee.email = email
            mock_employee_repo.get_by_email = AsyncMock(return_value=mock_employee)
            
            with patch('app.services.auth_service.verify_password') as mock_verify:
                mock_verify.return_value = True
                
                # Act
                result = await auth_service.authenticate(email, password)
                
                # Assert
                assert result is not None
                assert result['user_type'] == 'employee'
                assert result['role'] == 'admin'

    @pytest.mark.asyncio
    async def test_authenticate_universal_customer(self, auth_service, mock_customer_repo):
        """Универсальная аутентификация - покупатель"""
        # Arrange
        email = "customer@test.ru"
        password = "customer123"
        
        # Сотрудник не найден
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = None
            
            # Покупатель найден
            mock_customer = MagicMock()
            mock_customer.email = email
            mock_customer.password_hash = '$argon2id$test$hash'
            mock_customer_repo.get_by_email = AsyncMock(return_value=mock_customer)
            
            with patch('app.services.auth_service.verify_password') as mock_verify:
                mock_verify.return_value = True
                
                # Act
                result = await auth_service.authenticate(email, password)
                
                # Assert
                assert result is not None
                assert result['user_type'] == 'customer'
                assert result['role'] == 'customer'

    @pytest.mark.asyncio
    async def test_authenticate_universal_failure(self, auth_service, mock_customer_repo, mock_employee_repo):
        """Универсальная аутентификация - неудача"""
        # Arrange
        email = "unknown@test.ru"
        password = "wrongpassword"
        
        # Сотрудник не найден в конфиге
        with patch('app.services.auth_service.config') as mock_config:
            mock_config.get_employee_by_email.return_value = None
            
            # Покупатель не найден в БД
            mock_customer_repo.get_by_email = AsyncMock(return_value=None)
            
            # Act
            result = await auth_service.authenticate(email, password)
            
            # Assert
            assert result is None

    def test_create_tokens(self, auth_service):
        """Создание токенов"""
        # Arrange
        email = "admin@shopeasy.ru"
        role = "admin"
        user_type = "employee"
        
        # Act
        with patch('app.services.auth_service.create_access_token') as mock_access:
            mock_access.return_value = "access_token_123"
            with patch('app.services.auth_service.create_refresh_token') as mock_refresh:
                mock_refresh.return_value = "refresh_token_456"
                
                access_token, refresh_token = auth_service.create_tokens(email, role, user_type)
                
                # Assert
                assert access_token == "access_token_123"
                assert refresh_token == "refresh_token_456"
                # create_access_token вызывается с data dict, а не kwargs
                mock_access.assert_called_once()
                call_args = mock_access.call_args
                assert call_args[0][0] == {'sub': email, 'role': role, 'user_type': user_type}
                mock_refresh.assert_called_once()
                call_args = mock_refresh.call_args
                assert call_args[0][0] == {'sub': email, 'role': role, 'user_type': user_type}


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
