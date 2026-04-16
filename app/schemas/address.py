"""
Pydantic схемы для адресов.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal


class AddressCreate(BaseModel):
    """Схема для создания адреса"""
    country: Optional[str] = Field(None, max_length=100)
    city: str = Field(..., min_length=1, max_length=100)
    street: str = Field(..., min_length=1, max_length=255)
    house: str = Field(..., min_length=1, max_length=20)
    apartment: Optional[str] = Field(None, max_length=20)
    postal_code: Optional[str] = Field(None, max_length=20)
    address_type: Literal["delivery", "payment"] = Field(..., description="Тип адреса: delivery или payment")


class AddressUpdate(BaseModel):
    """Схема для обновления адреса"""
    country: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    street: Optional[str] = Field(None, min_length=1, max_length=255)
    house: Optional[str] = Field(None, min_length=1, max_length=20)
    apartment: Optional[str] = Field(None, max_length=20)
    postal_code: Optional[str] = Field(None, max_length=20)
    address_type: Optional[Literal["delivery", "payment"]] = None


class AddressResponse(BaseModel):
    """Схема ответа с данными адреса"""
    address_id: int
    customer_id: int
    country: Optional[str] = None
    city: str
    street: str
    house: str
    apartment: Optional[str] = None
    postal_code: Optional[str] = None
    address_type: str

    class Config:
        from_attributes = True
