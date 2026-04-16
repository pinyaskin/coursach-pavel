"""
Репозиторий для работы с заказами.
"""

from typing import List, Optional, Tuple
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.order import Order
from app.models.order_item import OrderItem


class OrderRepository:
    """Репозиторий для операций с заказами"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        """
        Получить заказ по ID.

        Args:
            order_id: ID заказа

        Returns:
            Order или None
        """
        result = await self.session.execute(
            select(Order)
            .options(selectinload(Order.items).selectinload(OrderItem.product))
            .where(Order.order_id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_by_customer_id(
        self,
        customer_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Order], int]:
        """
        Получить заказы покупателя.

        Args:
            customer_id: ID покупателя
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список заказов, общее количество)
        """
        # Подсчет общего количества
        count_query = select(func.count()).select_from(Order).where(Order.customer_id == customer_id)
        count_result = await self.session.execute(count_query)
        total = count_result.scalar()

        # Получение заказов
        query = (
            select(Order)
            .options(selectinload(Order.items).selectinload(OrderItem.product))
            .where(Order.customer_id == customer_id)
            .order_by(Order.order_date.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        orders = list(result.scalars().all())

        return orders, total

    async def get_all(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Order], int]:
        """
        Получить все заказы.

        Args:
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список заказов, общее количество)
        """
        # Подсчет общего количества
        count_result = await self.session.execute(select(func.count()).select_from(Order))
        total = count_result.scalar()

        # Получение заказов
        query = (
            select(Order)
            .options(selectinload(Order.items).selectinload(OrderItem.product))
            .order_by(Order.order_date.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        orders = list(result.scalars().all())

        return orders, total

    async def create(self, order: Order, items: List[OrderItem]) -> Tuple[Order, List[OrderItem]]:
        """
        Создать заказ с позициями.

        Args:
            order: Объект заказа
            items: Список позиций заказа

        Returns:
            Кортеж (заказ, список позиций)
        """
        self.session.add(order)
        await self.session.flush()  # Получаем order_id

        for item in items:
            item.order_id = order.order_id
            self.session.add(item)

        await self.session.commit()
        await self.session.refresh(order)

        return order, items

    async def update_status(self, order: Order, status: str) -> Order:
        """
        Обновить статус заказа.

        Args:
            order: Объект заказа
            status: Новый статус

        Returns:
            Обновленный заказ
        """
        order.order_status = status
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def update_total(self, order: Order, total: Decimal) -> Order:
        """
        Обновить сумму заказа.

        Args:
            order: Объект заказа
            total: Новая сумма

        Returns:
            Обновленный заказ
        """
        order.total_amount = total
        await self.session.commit()
        await self.session.refresh(order)
        return order

    async def add_item(self, order_item: OrderItem) -> OrderItem:
        """
        Добавить позицию в заказ.

        Args:
            order_item: Объект позиции

        Returns:
            Добавленная позиция
        """
        self.session.add(order_item)
        await self.session.commit()
        await self.session.refresh(order_item)
        return order_item

    async def delete_item(self, order_item: OrderItem) -> bool:
        """
        Удалить позицию из заказа.

        Args:
            order_item: Объект позиции

        Returns:
            True если удалена
        """
        await self.session.delete(order_item)
        await self.session.commit()
        return True

    async def get_item_by_id(self, order_item_id: int) -> Optional[OrderItem]:
        """
        Получить позицию заказа по ID.

        Args:
            order_item_id: ID позиции

        Returns:
            OrderItem или None
        """
        result = await self.session.execute(
            select(OrderItem)
            .options(selectinload(OrderItem.product))
            .where(OrderItem.order_item_id == order_item_id)
        )
        return result.scalar_one_or_none()

    async def get_items_by_order_id(self, order_id: int) -> List[OrderItem]:
        """
        Получить все позиции заказа.

        Args:
            order_id: ID заказа

        Returns:
            Список позиций
        """
        result = await self.session.execute(
            select(OrderItem)
            .options(selectinload(OrderItem.product))
            .where(OrderItem.order_id == order_id)
        )
        return list(result.scalars().all())

    async def customer_has_purchased_product(self, customer_id: int, product_id: int) -> bool:
        """
        Проверить покупал ли покупатель данный товар.

        Args:
            customer_id: ID покупателя
            product_id: ID товара

        Returns:
            True если покупал
        """
        from app.models.order import Order
        result = await self.session.execute(
            select(OrderItem)
            .join(Order)
            .where(
                Order.customer_id == customer_id,
                OrderItem.product_id == product_id
            )
        )
        return result.scalar_one_or_none() is not None
