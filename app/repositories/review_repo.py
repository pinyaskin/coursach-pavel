"""
Репозиторий для работы с отзывами.
"""

from typing import List, Optional, Tuple

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.review import Review


class ReviewRepository:
    """Репозиторий для операций с отзывами"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, review_id: int) -> Optional[Review]:
        """
        Получить отзыв по ID.

        Args:
            review_id: ID отзыва

        Returns:
            Review или None
        """
        result = await self.session.execute(
            select(Review)
            .options(selectinload(Review.product), selectinload(Review.customer))
            .where(Review.review_id == review_id)
        )
        return result.scalar_one_or_none()

    async def get_by_product_id(
        self,
        product_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Review], int]:
        """
        Получить отзывы по ID товара.

        Args:
            product_id: ID товара
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список отзывов, общее количество)
        """
        count_result = await self.session.execute(
            select(func.count()).select_from(Review).where(Review.product_id == product_id)
        )
        total = count_result.scalar()

        query = (
            select(Review)
            .options(selectinload(Review.customer))
            .where(Review.product_id == product_id)
            .order_by(Review.review_date.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        reviews = list(result.scalars().all())

        return reviews, total

    async def get_by_customer_id(
        self,
        customer_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Review], int]:
        """
        Получить отзывы по ID покупателя.

        Args:
            customer_id: ID покупателя
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список отзывов, общее количество)
        """
        count_result = await self.session.execute(
            select(func.count()).select_from(Review).where(Review.customer_id == customer_id)
        )
        total = count_result.scalar()

        query = (
            select(Review)
            .options(selectinload(Review.product))
            .where(Review.customer_id == customer_id)
            .order_by(Review.review_date.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        reviews = list(result.scalars().all())

        return reviews, total

    async def get_all(
        self,
        product_id: Optional[int] = None,
        min_rating: Optional[int] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Review], int]:
        """
        Получить все отзывы с фильтрами.

        Args:
            product_id: ID товара (опционально)
            min_rating: Минимальный рейтинг (опционально)
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список отзывов, общее количество)
        """
        conditions = []
        if product_id is not None:
            conditions.append(Review.product_id == product_id)
        if min_rating is not None:
            conditions.append(Review.rating >= min_rating)

        count_query = select(func.count()).select_from(Review)
        if conditions:
            count_query = count_query.where(and_(*conditions))
        
        count_result = await self.session.execute(count_query)
        total = count_result.scalar()

        query = (
            select(Review)
            .options(selectinload(Review.customer), selectinload(Review.product))
        )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(Review.review_date.desc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        reviews = list(result.scalars().all())

        return reviews, total

    async def create(self, review: Review) -> Review:
        """
        Создать отзыв.

        Args:
            review: Объект отзыва

        Returns:
            Созданный отзыв
        """
        self.session.add(review)
        await self.session.commit()
        await self.session.refresh(review)
        return review

    async def update(self, review: Review, **kwargs) -> Review:
        """
        Обновить отзыв.

        Args:
            review: Объект отзыва
            **kwargs: Поля для обновления

        Returns:
            Обновленный отзыв
        """
        for key, value in kwargs.items():
            if hasattr(review, key):
                setattr(review, key, value)
        
        await self.session.commit()
        await self.session.refresh(review)
        return review

    async def delete(self, review: Review) -> None:
        """
        Удалить отзыв.

        Args:
            review: Объект отзыва
        """
        await self.session.delete(review)
        await self.session.commit()

    async def exists_for_product_by_customer(self, product_id: int, customer_id: int) -> bool:
        """
        Проверить существует ли отзыв от покупателя для товара.

        Args:
            product_id: ID товара
            customer_id: ID покупателя

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Review).where(
                and_(
                    Review.product_id == product_id,
                    Review.customer_id == customer_id
                )
            )
        )
        return result.scalar_one_or_none() is not None

    async def get_average_rating(self, product_id: int) -> Optional[float]:
        """
        Получить средний рейтинг товара.

        Args:
            product_id: ID товара

        Returns:
            Средний рейтинг или None
        """
        result = await self.session.execute(
            select(func.avg(Review.rating)).where(Review.product_id == product_id)
        )
        avg = result.scalar()
        return float(avg) if avg else None
