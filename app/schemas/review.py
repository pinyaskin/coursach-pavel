"""
Pydantic схемы для отзывов.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ReviewCreate(BaseModel):
    """Схема для создания отзыва"""
    rating: int = Field(..., ge=1, le=5, description="Рейтинг (1-5)")
    review_text: Optional[str] = Field(None, description="Текст отзыва")


class ReviewUpdate(BaseModel):
    """Схема для обновления отзыва"""
    rating: Optional[int] = Field(None, ge=1, le=5, description="Рейтинг (1-5)")
    review_text: Optional[str] = Field(None, description="Текст отзыва")


class ReviewResponse(BaseModel):
    """Схема ответа с данными отзыва"""
    model_config = ConfigDict(from_attributes=True)
    
    review_id: int
    product_id: int
    customer_id: int
    customer_name: Optional[str] = None
    rating: int
    review_text: Optional[str]
    review_date: datetime
