"""
Pydantic схемы для платежей.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


class PaymentCreate(BaseModel):
    """Схема для создания платежа"""
    payment_method: str = Field(..., description="Способ оплаты: card, cash, online")
    amount: Optional[Decimal] = Field(None, gt=0, description="Сумма платежа (если не указана, берется из заказа)")


class PaymentUpdateStatus(BaseModel):
    """Схема для обновления статуса платежа"""
    payment_status: str = Field(..., description="Новый статус платежа")


class PaymentResponse(BaseModel):
    """Схема ответа с данными платежа"""
    model_config = ConfigDict(from_attributes=True)
    
    payment_id: int
    order_id: int
    payment_method: str
    payment_status: str
    payment_date: datetime
    amount: Decimal
