"""
Pydantic схемы для категорий.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class CategoryCreate(BaseModel):
    """Схема для создания категории"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    parent_category_id: Optional[int] = None


class CategoryUpdate(BaseModel):
    """Схема для обновления категории"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    parent_category_id: Optional[int] = None


class CategoryResponse(BaseModel):
    """Схема ответа с данными категории"""
    category_id: int
    name: str
    description: Optional[str] = None
    parent_category_id: Optional[int] = None

    class Config:
        from_attributes = True


class CategoryWithChildrenResponse(CategoryResponse):
    """Схема категории с дочерними категориями"""
    children: List["CategoryResponse"] = []
