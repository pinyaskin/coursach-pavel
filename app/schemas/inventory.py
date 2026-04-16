"""
Pydantic схемы для складских остатков и журнала движений.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class InventoryResponse(BaseModel):
    """Схема ответа с данными об остатках"""
    model_config = ConfigDict(from_attributes=True)
    
    inventory_id: int
    product_id: int
    quantity: int
    warehouse_location: Optional[str] = None


class InventoryUpdate(BaseModel):
    """Схема для обновления остатков"""
    quantity: Optional[int] = Field(None, ge=0)
    warehouse_location: Optional[str] = Field(None, max_length=100)


class InventoryLogCreate(BaseModel):
    """Схема для записи в журнал движений"""
    product_id: int
    change_type: str = Field(..., description="Тип операции: income, expense, adjustment")
    quantity_change: int = Field(..., description="Изменение количества (+/-)")
    reference: Optional[str] = Field(None, max_length=255, description="Номер документа")
    supplier_id: Optional[int] = None
    responsible_employee_id: Optional[int] = None


class InventoryLogResponse(BaseModel):
    """Схема ответа с данными журнала"""
    model_config = ConfigDict(from_attributes=True, json_schema_extra={'event_date': {'type': 'string', 'format': 'date-time'}})
    
    log_id: int
    product_id: int
    employee_id: Optional[int] = None
    supplier_id: Optional[int] = None
    change_type: str
    quantity_change: int
    event_date: datetime
    reference: Optional[str] = None
    responsible_employee_id: Optional[int] = None


class InventoryLogListResponse(BaseModel):
    """Схема ответа со списком записей журнала"""
    model_config = ConfigDict(from_attributes=True)
    
    items: List[InventoryLogResponse]
    total: int
