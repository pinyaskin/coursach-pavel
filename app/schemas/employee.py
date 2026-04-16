"""
Pydantic схемы для сотрудников.
"""

from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional
from datetime import date


class EmployeeCreate(BaseModel):
    """Схема для создания сотрудника"""
    full_name: str = Field(..., description="ФИО сотрудника")
    role: str = Field(..., description="Роль: manager, admin")
    email: Optional[EmailStr] = Field(None, description="Email")
    phone: Optional[str] = Field(None, description="Телефон")
    department: Optional[str] = Field(None, description="Отдел")
    hire_date: Optional[date] = Field(None, description="Дата приема на работу")


class EmployeeUpdate(BaseModel):
    """Схема для обновления сотрудника"""
    full_name: Optional[str] = Field(None, description="ФИО сотрудника")
    role: Optional[str] = Field(None, description="Роль: manager, admin")
    email: Optional[EmailStr] = Field(None, description="Email")
    phone: Optional[str] = Field(None, description="Телефон")
    department: Optional[str] = Field(None, description="Отдел")
    hire_date: Optional[date] = Field(None, description="Дата приема на работу")


class EmployeeResponse(BaseModel):
    """Схема ответа с данными сотрудника"""
    model_config = ConfigDict(from_attributes=True)
    
    employee_id: int
    full_name: str
    role: str
    email: Optional[str]
    phone: Optional[str]
    department: Optional[str]
    hire_date: Optional[date]
