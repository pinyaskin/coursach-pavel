"""
Pydantic схемы для отгрузок.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ShipmentCreate(BaseModel):
    """Схема для создания отгрузки"""
    carrier: str = Field(..., description="Транспортная компания")
    tracking_number: Optional[str] = Field(None, description="Трекер-номер")
    estimated_delivery: Optional[datetime] = Field(None, description="Планируемая дата доставки")


class ShipmentUpdate(BaseModel):
    """Схема для обновления отгрузки"""
    carrier: Optional[str] = Field(None, description="Транспортная компания")
    tracking_number: Optional[str] = Field(None, description="Трекер-номер")
    estimated_delivery: Optional[datetime] = Field(None, description="Планируемая дата доставки")


class ShipmentUpdateStatus(BaseModel):
    """Схема для обновления статуса отгрузки"""
    status: str = Field(..., description="Новый статус отгрузки")


class ShipmentResponse(BaseModel):
    """Схема ответа с данными отгрузки"""
    model_config = ConfigDict(from_attributes=True)
    
    shipment_id: int
    order_id: int
    employee_id: Optional[int]
    carrier: str
    tracking_number: Optional[str]
    status: str
    shipped_date: Optional[datetime]
    estimated_delivery: Optional[datetime]
    actual_delivery: Optional[datetime]
