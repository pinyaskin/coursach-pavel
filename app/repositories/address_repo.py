"""
Репозиторий для работы с адресами.
"""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.address import Address


class AddressRepository:
    """Репозиторий для операций с адресами"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, address_id: int) -> Optional[Address]:
        """
        Получить адрес по ID.

        Args:
            address_id: ID адреса

        Returns:
            Address или None
        """
        result = await self.session.execute(
            select(Address).where(Address.address_id == address_id)
        )
        return result.scalar_one_or_none()

    async def get_by_customer(self, customer_id: int) -> List[Address]:
        """
        Получить все адреса покупателя.

        Args:
            customer_id: ID покупателя

        Returns:
            Список адресов
        """
        result = await self.session.execute(
            select(Address).where(Address.customer_id == customer_id)
        )
        return list(result.scalars().all())

    async def create(self, address: Address) -> Address:
        """
        Создать адрес.

        Args:
            address: Объект адреса

        Returns:
            Созданный адрес
        """
        self.session.add(address)
        await self.session.commit()
        await self.session.refresh(address)
        return address

    async def update(self, address: Address, **kwargs) -> Address:
        """
        Обновить адрес.

        Args:
            address: Объект адреса для обновления
            **kwargs: Поля для обновления

        Returns:
            Обновленный адрес
        """
        for field, value in kwargs.items():
            if value is not None and hasattr(address, field):
                setattr(address, field, value)

        await self.session.commit()
        await self.session.refresh(address)
        return address

    async def delete(self, address: Address) -> bool:
        """
        Удалить адрес.

        Args:
            address: Объект адреса

        Returns:
            True если удален
        """
        await self.session.delete(address)
        await self.session.commit()
        return True

    async def exists(self, address_id: int, customer_id: int) -> bool:
        """
        Проверить существование адреса у покупателя.

        Args:
            address_id: ID адреса
            customer_id: ID покупателя для проверки прав

        Returns:
            True если существует и принадлежит покупателю
        """
        result = await self.session.execute(
            select(Address).where(
                Address.address_id == address_id,
                Address.customer_id == customer_id
            )
        )
        return result.scalar_one_or_none() is not None
