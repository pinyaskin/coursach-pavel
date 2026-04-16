"""
Репозиторий для работы со складскими остатками и журналом движений.
"""

from typing import List, Optional, Tuple
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.inventory import Inventory
from app.models.inventory_log import InventoryLog


class InventoryRepository:
    """Репозиторий для операций со складскими остатками"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_product_id(self, product_id: int) -> Optional[Inventory]:
        """
        Получить остатки по ID товара.

        Args:
            product_id: ID товара

        Returns:
            Inventory или None
        """
        result = await self.session.execute(
            select(Inventory)
            .options(selectinload(Inventory.product))
            .where(Inventory.product_id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Inventory]:
        """
        Получить все остатки.

        Returns:
            Список остатков
        """
        result = await self.session.execute(
            select(Inventory).options(selectinload(Inventory.product))
        )
        return list(result.scalars().all())

    async def get_or_create(self, product_id: int) -> Inventory:
        """
        Получить или создать запись об остатках.

        Args:
            product_id: ID товара

        Returns:
            Inventory
        """
        inventory = await self.get_by_product_id(product_id)
        
        if not inventory:
            inventory = Inventory(product_id=product_id, quantity=0)
            self.session.add(inventory)
            await self.session.commit()
            await self.session.refresh(inventory)
        
        return inventory

    async def update_quantity(self, product_id: int, quantity: int) -> Inventory:
        """
        Обновить количество товара.

        Args:
            product_id: ID товара
            quantity: Новое количество

        Returns:
            Обновленный Inventory
        """
        inventory = await self.get_or_create(product_id)
        inventory.quantity = quantity
        await self.session.commit()
        await self.session.refresh(inventory)
        return inventory

    async def adjust_quantity(
        self,
        product_id: int,
        quantity_change: int,
        change_type: str,
        employee_id: Optional[int] = None,
        supplier_id: Optional[int] = None,
        reference: Optional[str] = None,
        responsible_employee_id: Optional[int] = None
    ) -> Tuple[Inventory, InventoryLog]:
        """
        Изменить количество товара с записью в журнал.

        Args:
            product_id: ID товара
            quantity_change: Изменение количества (+/-)
            change_type: Тип операции (income, expense, adjustment)
            employee_id: ID сотрудника, сделавшего запись
            supplier_id: ID поставщика (для прихода)
            reference: Номер документа
            responsible_employee_id: ID ответственного сотрудника

        Returns:
            Кортеж (Inventory, InventoryLog)
        """
        inventory = await self.get_or_create(product_id)
        
        # Обновляем количество
        inventory.quantity += quantity_change
        
        # Создаем запись в журнале
        log = InventoryLog(
            product_id=product_id,
            employee_id=employee_id,
            supplier_id=supplier_id,
            change_type=change_type,
            quantity_change=quantity_change,
            reference=reference,
            responsible_employee_id=responsible_employee_id
        )
        
        self.session.add(log)
        await self.session.commit()
        await self.session.refresh(inventory)
        await self.session.refresh(log)
        
        return inventory, log

    async def get_logs(
        self,
        product_id: Optional[int] = None,
        change_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[InventoryLog], int]:
        """
        Получить записи журнала.

        Args:
            product_id: Фильтр по товару
            change_type: Фильтр по типу операции
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список записей, общее количество)
        """
        # Базовый запрос для подсчета
        count_query = select(func.count()).select_from(InventoryLog)
        
        # Базовый запрос для данных
        query = select(InventoryLog).options(
            selectinload(InventoryLog.product),
            selectinload(InventoryLog.supplier),
            selectinload(InventoryLog.employee)
        )

        filters = []
        if product_id is not None:
            filters.append(InventoryLog.product_id == product_id)
        if change_type is not None:
            filters.append(InventoryLog.change_type == change_type)

        if filters:
            count_query = count_query.where(*filters)
            query = query.where(*filters)

        # Получаем общее количество
        count_result = await self.session.execute(count_query)
        total = count_result.scalar()

        # Сортируем по дате (новые сначала)
        query = query.order_by(InventoryLog.event_date.desc())
        query = query.offset(offset).limit(limit)

        result = await self.session.execute(query)
        logs = list(result.scalars().all())

        return logs, total

    async def create_log(self, log: InventoryLog) -> InventoryLog:
        """
        Создать запись в журнале.

        Args:
            log: Объект записи

        Returns:
            Созданная запись
        """
        self.session.add(log)
        await self.session.commit()
        await self.session.refresh(log)
        return log
