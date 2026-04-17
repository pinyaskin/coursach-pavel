"""
Сервис аутентификации.
Обрабатывает вход для покупателей и сотрудников.
"""

from typing import Optional, Tuple

from app.config import config
from app.utils.security import verify_password
from app.utils.jwt import create_access_token, create_refresh_token
from app.repositories.customer_repo import CustomerRepository
from app.repositories.employee_repo import EmployeeRepository


class AuthService:
    """Сервис аутентификации"""
    
    def __init__(self, customer_repo: CustomerRepository, employee_repo: EmployeeRepository):
        self.customer_repo = customer_repo
        self.employee_repo = employee_repo
    
    async def authenticate_employee(self, email: str, password: str) -> Optional[dict]:
        """
        Аутентификация сотрудника.

        Проверяет пароль из конфига и находит профиль в БД.

        Args:
            email: Email сотрудника
            password: Пароль

        Returns:
            Данные сотрудника или None
        """
        import logging
        logger = logging.getLogger(__name__)
        
        # Ищем сотрудника в конфиге
        employee_config = config.get_employee_by_email(email)
        logger.info(f"Employee config found: {employee_config is not None}")

        if not employee_config:
            logger.warning(f"Employee not found in config: {email}")
            return None

        # Проверяем пароль
        password_valid = verify_password(password, employee_config.get("password_hash", ""))
        logger.info(f"Password valid: {password_valid}")
        
        if not password_valid:
            logger.warning(f"Invalid password for: {email}")
            return None

        # Ищем профиль в БД
        employee = await self.employee_repo.get_by_email(email)
        logger.info(f"Employee in DB: {employee is not None}")

        if not employee:
            logger.warning(f"Employee not found in DB: {email}")
            return None

        return {
            "email": email,
            "role": employee_config.get("role"),
            "user_type": "employee",
            "employee": employee
        }
    
    async def authenticate_customer(self, email: str, password: str) -> Optional[dict]:
        """
        Аутентификация покупателя.
        
        Args:
            email: Email покупателя
            password: Пароль
            
        Returns:
            Данные покупателя или None
        """
        customer = await self.customer_repo.get_by_email(email)
        
        if not customer:
            return None
        
        if not verify_password(password, customer.password_hash):
            return None
        
        return {
            "email": email,
            "role": "customer",
            "user_type": "customer",
            "customer": customer
        }
    
    async def authenticate(self, email: str, password: str) -> Optional[dict]:
        """
        Универсальная аутентификация.

        Сначала проверяем сотрудников, потом покупателей.

        Args:
            email: Email
            password: Пароль

        Returns:
            Данные пользователя или None
        """
        import sys
        print(f"DEBUG: Authenticating: {email}", file=sys.stderr, flush=True)
        
        # Пробуем аутентифицировать как сотрудника
        employee_data = await self.authenticate_employee(email, password)
        print(f"DEBUG: Employee auth result: {employee_data is not None}", file=sys.stderr, flush=True)
        if employee_data:
            return employee_data

        # Пробуем аутентифицировать как покупателя
        customer_data = await self.authenticate_customer(email, password)
        print(f"DEBUG: Customer auth result: {customer_data is not None}", file=sys.stderr, flush=True)
        if customer_data:
            return customer_data

        print(f"DEBUG: Authentication failed: {email}", file=sys.stderr, flush=True)
        return None
    
    def create_tokens(self, email: str, role: str, user_type: str) -> Tuple[str, str]:
        """
        Создание пары токенов.
        
        Args:
            email: Email пользователя
            role: Роль
            user_type: Тип пользователя (customer/employee)
            
        Returns:
            (access_token, refresh_token)
        """
        token_data = {
            "sub": email,
            "role": role,
            "user_type": user_type
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return access_token, refresh_token
