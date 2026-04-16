"""
Pydantic схемы для аутентификации.
"""

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Запрос на вход"""
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    """Запрос на регистрацию покупателя"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Минимум 8 символов")
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: str | None = None


class CustomerResponse(BaseModel):
    """Ответ с данными покупателя"""
    customer_id: int
    email: str
    full_name: str
    phone: str | None = None

    class Config:
        from_attributes = True


class EmployeeResponse(BaseModel):
    """Ответ с данными сотрудника"""
    employee_id: int
    email: str
    full_name: str
    role: str

    class Config:
        from_attributes = True
