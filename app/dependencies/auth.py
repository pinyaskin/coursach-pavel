"""
Зависимости для аутентификации и авторизации.
"""

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.utils.jwt import verify_access_token
from app.repositories.customer_repo import CustomerRepository
from app.repositories.employee_repo import EmployeeRepository


# HTTP Bearer схема
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Получение текущего пользователя из токена.
    
    Args:
        credentials: Bearer токен
        db: Сессия БД
        
    Returns:
        Данные пользователя {email, role, user_type, user_object}
        
    Raises:
        HTTPException: 401 если токен невалиден
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется аутентификация",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    payload = verify_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email = payload.get("sub")
    role = payload.get("role")
    user_type = payload.get("user_type")
    
    if not email or not role or not user_type:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Получаем объект пользователя из БД
    user = None
    if user_type == "employee":
        employee_repo = EmployeeRepository(db)
        user = await employee_repo.get_by_email(email)
    else:  # customer
        customer_repo = CustomerRepository(db)
        user = await customer_repo.get_by_email(email)
    
    return {
        "email": email,
        "role": role,
        "user_type": user_type,
        "user": user
    }


def require_role(*allowed_roles: str):
    """
    Декоратор для проверки роли пользователя.
    
    Args:
        allowed_roles: Разрешенные роли
        
    Returns:
        Зависимость FastAPI
    """
    async def check_role(
        current_user: dict = Depends(get_current_user)
    ) -> dict:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав"
            )
        return current_user
    
    return check_role


# Готовые зависимости для ролей
require_admin = require_role("admin")
require_manager = require_role("manager", "admin")
require_employee = require_role("manager", "admin")
require_customer_or_employee = require_role("customer", "manager", "admin")


async def get_current_customer(
    current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Получение текущего покупателя.
    
    Проверяет что пользователь является покупателем.
    
    Returns:
        Данные покупателя {customer: Customer object, ...}
    
    Raises:
        HTTPException: 403 если пользователь не покупатель
    """
    if current_user.get("user_type") != "customer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Требуется аутентификация покупателя"
        )
    
    return {
        "customer": current_user.get("user"),
        "email": current_user.get("email"),
        "role": current_user.get("role")
    }
