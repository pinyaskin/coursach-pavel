"""
Репозиторий для работы с категориями.
"""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category


class CategoryRepository:
    """Репозиторий для операций с категориями"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, category_id: int) -> Optional[Category]:
        """
        Получить категорию по ID.

        Args:
            category_id: ID категории

        Returns:
            Category или None
        """
        result = await self.session.execute(
            select(Category)
            .options(selectinload(Category.children))
            .where(Category.category_id == category_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Category]:
        """
        Получить все корневые категории.

        Returns:
            Список корневых категорий
        """
        result = await self.session.execute(
            select(Category)
            .where(Category.parent_category_id.is_(None))
        )
        return list(result.scalars().all())

    async def get_all_flat(self) -> List[Category]:
        """
        Получить все категории плоским списком.

        Returns:
            Плоский список категорий
        """
        result = await self.session.execute(select(Category))
        return list(result.scalars().all())

    async def create(self, category: Category) -> Category:
        """
        Создать категорию.

        Args:
            category: Объект категории

        Returns:
            Созданная категория
        """
        self.session.add(category)
        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def update(self, category: Category, **kwargs) -> Category:
        """
        Обновить категорию.

        Args:
            category: Объект категории для обновления
            **kwargs: Поля для обновления

        Returns:
            Обновленная категория
        """
        for field, value in kwargs.items():
            if value is not None and hasattr(category, field):
                setattr(category, field, value)

        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def delete(self, category: Category) -> bool:
        """
        Удалить категорию.

        Args:
            category: Объект категории

        Returns:
            True если удалена
        """
        await self.session.delete(category)
        await self.session.commit()
        return True

    async def exists(self, category_id: int) -> bool:
        """
        Проверить существование категории.

        Args:
            category_id: ID категории

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Category).where(Category.category_id == category_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_parent(self, parent_id: int) -> List[Category]:
        """
        Получить дочерние категории.

        Args:
            parent_id: ID родительской категории

        Returns:
            Список дочерних категорий
        """
        result = await self.session.execute(
            select(Category).where(Category.parent_category_id == parent_id)
        )
        return list(result.scalars().all())
