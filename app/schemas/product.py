"""
Pydantic схемы для товаров.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal


class ProductCreate(BaseModel):
    """Схема для создания товара"""
    sku: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0)
    weight: Optional[Decimal] = Field(None, gt=0)
    brand: Optional[str] = Field(None, max_length=100)
    is_active: bool = True
    supplier_id: Optional[int] = None
    category_id: Optional[int] = None


class ProductUpdate(BaseModel):
    """Схема для обновления товара"""
    sku: Optional[str] = Field(None, min_length=1, max_length=50)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0)
    weight: Optional[Decimal] = Field(None, gt=0)
    brand: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None
    supplier_id: Optional[int] = None
    category_id: Optional[int] = None


class ProductResponse(BaseModel):
    """Схема ответа с данными товара"""
    product_id: int
    sku: str
    name: str
    description: Optional[str] = None
    price: Decimal
    weight: Optional[Decimal] = None
    brand: Optional[str] = None
    is_active: bool
    supplier_id: Optional[int] = None
    category_id: Optional[int] = None
    category_name: Optional[str] = None

    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    """Схема ответа со списком товаров и пагинацией"""
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int

    class Config:
        from_attributes = True
