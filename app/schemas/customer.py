"""
Pydantic схемы для покупателей.
"""

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


class CustomerCreate(BaseModel):
    """Схема для создания покупателя"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Минимум 8 символов")
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)


class CustomerUpdate(BaseModel):
    """Схема для обновления покупателя"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)


class CustomerResponse(BaseModel):
    """Схема ответа с данными покупателя"""
    customer_id: int
    email: str
    full_name: str
    phone: Optional[str] = None
    registration_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class CustomerProfileResponse(CustomerResponse):
    """Расширенная схема профиля покупателя"""
    pass
