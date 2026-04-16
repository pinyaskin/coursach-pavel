"""
Pydantic схемы для избранного (wishlist).
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class WishlistItemResponse(BaseModel):
    """Элемент избранного"""
    id: int
    product_id: int
    product_name: str
    product_price: float
    product_image_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class WishlistResponse(BaseModel):
    """Список избранного"""
    items: List[WishlistItemResponse]
    total: int
