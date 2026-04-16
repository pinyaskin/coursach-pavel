"""
Репозиторий для работы с избранным (wishlist).
"""

from typing import List, Optional, Tuple
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.wishlist import Wishlist
from app.models.product import Product


class WishlistRepository:
    """Репозиторий для операций с избранным"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self, customer_id: int) -> Tuple[List[Wishlist], int]:
        """
        Получить все элементы избранного покупателя.

        Args:
            customer_id: ID покупателя

        Returns:
            Кортеж (список элементов, общее количество)
        """
        count_query = select(func.count()).select_from(Wishlist).where(Wishlist.customer_id == customer_id)
        total = (await self.session.execute(count_query)).scalar() or 0

        query = (
            select(Wishlist)
            .options(selectinload(Wishlist.product))
            .where(Wishlist.customer_id == customer_id)
        )
        result = await self.session.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def add(self, customer_id: int, product_id: int) -> Wishlist:
        """
        Добавить товар в избранное.

        Args:
            customer_id: ID покупателя
            product_id: ID товара

        Returns:
            Созданный элемент избранного
        """
        # Проверяем, есть ли уже в избранном
        existing = await self.get_by_product(customer_id, product_id)
        if existing:
            return existing

        wishlist_item = Wishlist(customer_id=customer_id, product_id=product_id)
        self.session.add(wishlist_item)
        await self.session.commit()
        await self.session.refresh(wishlist_item)
        return wishlist_item

    async def remove(self, customer_id: int, product_id: int) -> bool:
        """
        Удалить товар из избранного.

        Args:
            customer_id: ID покупателя
            product_id: ID товара

        Returns:
            True если удалено, False если не найдено
        """
        item = await self.get_by_product(customer_id, product_id)
        if not item:
            return False

        await self.session.delete(item)
        await self.session.commit()
        return True

    async def get_by_product(self, customer_id: int, product_id: int) -> Optional[Wishlist]:
        """
        Получить элемент избранного по товару.

        Args:
            customer_id: ID покупателя
            product_id: ID товара

        Returns:
            Wishlist или None
        """
        result = await self.session.execute(
            select(Wishlist).where(
                Wishlist.customer_id == customer_id,
                Wishlist.product_id == product_id
            )
        )
        return result.scalar_one_or_none()

    async def is_in_wishlist(self, customer_id: int, product_id: int) -> bool:
        """
        Проверить, есть ли товар в избранном.

        Args:
            customer_id: ID покупателя
            product_id: ID товара

        Returns:
            True если есть, False если нет
        """
        item = await self.get_by_product(customer_id, product_id)
        return item is not None
