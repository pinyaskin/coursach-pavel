"""
Репозиторий для работы с отгрузками.
"""

from typing import List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.shipment import Shipment


class ShipmentRepository:
    """Репозиторий для операций с отгрузками"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, shipment_id: int) -> Optional[Shipment]:
        """
        Получить отгрузку по ID.

        Args:
            shipment_id: ID отгрузки

        Returns:
            Shipment или None
        """
        result = await self.session.execute(
            select(Shipment)
            .options(selectinload(Shipment.order))
            .where(Shipment.shipment_id == shipment_id)
        )
        return result.scalar_one_or_none()

    async def get_by_order_id(self, order_id: int) -> Optional[Shipment]:
        """
        Получить отгрузку по ID заказа.

        Args:
            order_id: ID заказа

        Returns:
            Shipment или None
        """
        result = await self.session.execute(
            select(Shipment)
            .options(selectinload(Shipment.order))
            .where(Shipment.order_id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Shipment], int]:
        """
        Получить все отгрузки.

        Args:
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список отгрузок, общее количество)
        """
        count_result = await self.session.execute(select(func.count()).select_from(Shipment))
        total = count_result.scalar()

        query = (
            select(Shipment)
            .options(selectinload(Shipment.order))
            .order_by(Shipment.shipped_date.desc().nullsfirst())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        shipments = list(result.scalars().all())

        return shipments, total

    async def create(self, shipment: Shipment) -> Shipment:
        """
        Создать отгрузку.

        Args:
            shipment: Объект отгрузки

        Returns:
            Созданная отгрузка
        """
        self.session.add(shipment)
        await self.session.commit()
        await self.session.refresh(shipment)
        return shipment

    async def update(self, shipment: Shipment, **kwargs) -> Shipment:
        """
        Обновить отгрузку.

        Args:
            shipment: Объект отгрузки
            **kwargs: Поля для обновления

        Returns:
            Обновленная отгрузка
        """
        for key, value in kwargs.items():
            if hasattr(shipment, key):
                setattr(shipment, key, value)
        
        await self.session.commit()
        await self.session.refresh(shipment)
        return shipment

    async def update_status(self, shipment: Shipment, status: str) -> Shipment:
        """
        Обновить статус отгрузки.

        Args:
            shipment: Объект отгрузки
            status: Новый статус

        Returns:
            Обновленная отгрузка
        """
        shipment.status = status
        await self.session.commit()
        await self.session.refresh(shipment)
        return shipment

    async def exists_for_order(self, order_id: int) -> bool:
        """
        Проверить существует ли отгрузка для заказа.

        Args:
            order_id: ID заказа

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Shipment).where(Shipment.order_id == order_id)
        )
        return result.scalar_one_or_none() is not None
