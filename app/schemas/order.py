"""
Pydantic схемы для заказов и позиций заказа.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class OrderItemCreate(BaseModel):
    """Схема для создания позиции заказа"""
    product_id: int
    quantity: int = Field(..., ge=1, description="Количество товара (минимум 1)")


class OrderItemResponse(BaseModel):
    """Схема ответа с данными позиции заказа"""
    model_config = ConfigDict(from_attributes=True)
    
    order_item_id: int
    order_id: int
    product_id: int
    quantity: int
    price_per_unit: Decimal


class OrderCreate(BaseModel):
    """Схема для создания заказа"""
    items: List[OrderItemCreate] = Field(..., min_length=1, description="Список товаров в заказе")
    notes: Optional[str] = Field(None, max_length=500, description="Комментарий к заказу")


class OrderUpdateStatus(BaseModel):
    """Схема для обновления статуса заказа"""
    order_status: str = Field(..., description="Новый статус заказа")


class OrderResponse(BaseModel):
    """Схема ответа с данными заказа"""
    model_config = ConfigDict(from_attributes=True)
    
    order_id: int
    customer_id: int
    order_date: datetime
    order_status: str
    total_amount: Optional[Decimal] = None
    notes: Optional[str] = None


class OrderListResponse(BaseModel):
    """Схема ответа со списком заказов"""
    items: List[OrderResponse]
    total: int
