"""
Pydantic схемы для поставщиков.
"""

from pydantic import BaseModel, Field
from typing import Optional


class SupplierCreate(BaseModel):
    """Схема для создания поставщика"""
    name: str = Field(..., min_length=1, max_length=255)
    contact_info: Optional[str] = Field(None, max_length=255)


class SupplierUpdate(BaseModel):
    """Схема для обновления поставщика"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    contact_info: Optional[str] = Field(None, max_length=255)


class SupplierResponse(BaseModel):
    """Схема ответа с данными поставщика"""
    supplier_id: int
    name: str
    contact_info: Optional[str] = None

    class Config:
        from_attributes = True
