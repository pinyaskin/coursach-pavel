"""
Репозиторий для работы с поставщиками.
"""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.supplier import Supplier


class SupplierRepository:
    """Репозиторий для операций с поставщиками"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, supplier_id: int) -> Optional[Supplier]:
        """
        Получить поставщика по ID.

        Args:
            supplier_id: ID поставщика

        Returns:
            Supplier или None
        """
        result = await self.session.execute(
            select(Supplier).where(Supplier.supplier_id == supplier_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Supplier]:
        """
        Получить всех поставщиков.

        Returns:
            Список поставщиков
        """
        result = await self.session.execute(select(Supplier))
        return list(result.scalars().all())

    async def create(self, supplier: Supplier) -> Supplier:
        """
        Создать поставщика.

        Args:
            supplier: Объект поставщика

        Returns:
            Созданный поставщик
        """
        self.session.add(supplier)
        await self.session.commit()
        await self.session.refresh(supplier)
        return supplier

    async def update(self, supplier: Supplier, **kwargs) -> Supplier:
        """
        Обновить поставщика.

        Args:
            supplier: Объект поставщика для обновления
            **kwargs: Поля для обновления

        Returns:
            Обновленный поставщик
        """
        for field, value in kwargs.items():
            if value is not None and hasattr(supplier, field):
                setattr(supplier, field, value)

        await self.session.commit()
        await self.session.refresh(supplier)
        return supplier

    async def delete(self, supplier: Supplier) -> bool:
        """
        Удалить поставщика.

        Args:
            supplier: Объект поставщика

        Returns:
            True если удален
        """
        await self.session.delete(supplier)
        await self.session.commit()
        return True

    async def exists(self, supplier_id: int) -> bool:
        """
        Проверить существование поставщика.

        Args:
            supplier_id: ID поставщика

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Supplier).where(Supplier.supplier_id == supplier_id)
        )
        return result.scalar_one_or_none() is not None
