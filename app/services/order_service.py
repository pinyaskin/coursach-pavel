"""
Сервис для управления заказами.
"""

from typing import List, Tuple
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.inventory import Inventory
from app.repositories.order_repo import OrderRepository
from app.repositories.inventory_repo import InventoryRepository
from app.repositories.product_repo import ProductRepository


class OrderService:
    """Сервис для операций с заказами"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.inventory_repo = InventoryRepository(db)
        self.product_repo = ProductRepository(db)

    async def create_order(
        self,
        customer_id: int,
        items: List[dict],
        notes: str = None
    ) -> Tuple[Order, List[OrderItem]]:
        """
        Создать заказ с проверкой наличия товаров.

        Args:
            customer_id: ID покупателя
            items: Список товаров [{"product_id": int, "quantity": int}]
            notes: Комментарий к заказу

        Returns:
            Кортеж (заказ, список позиций)

        Raises:
            ValueError: Если товара нет в наличии
        """
        # Проверяем наличие товаров и рассчитываем сумму
        order_items = []
        total_amount = Decimal("0.00")

        for item_data in items:
            product = await self.product_repo.get_by_id(item_data["product_id"])
            if not product:
                raise ValueError(f"Товар с ID {item_data['product_id']} не найден")

            if not product.is_active:
                raise ValueError(f"Товар '{product.name}' не активен")

            # Проверяем остатки
            inventory = await self.inventory_repo.get_by_product_id(item_data["product_id"])
            available_qty = inventory.quantity if inventory else 0

            if available_qty < item_data["quantity"]:
                raise ValueError(
                    f"Недостаточно товара '{product.name}'. "
                    f"Запрошено: {item_data['quantity']}, доступно: {available_qty}"
                )

            # Создаем позицию заказа
            order_item = OrderItem(
                product_id=product.product_id,
                quantity=item_data["quantity"],
                price_per_unit=product.price
            )
            order_items.append(order_item)

            # Добавляем к сумме
            total_amount += product.price * item_data["quantity"]

        # Создаем заказ
        order = Order(
            customer_id=customer_id,
            order_status="pending",
            notes=notes,
            total_amount=total_amount
        )

        # Сохраняем заказ и позиции
        created_order, created_items = await self.order_repo.create(order, order_items)

        # Списываем товары со склада
        for item_data, order_item in zip(items, created_items):
            await self.inventory_repo.adjust_quantity(
                product_id=item_data["product_id"],
                quantity_change=-item_data["quantity"],
                change_type="expense",
                reference=f"Заказ №{created_order.order_id}"
            )

        return created_order, created_items

    async def calculate_order_total(self, order_id: int) -> Decimal:
        """
        Пересчитать сумму заказа.

        Args:
            order_id: ID заказа

        Returns:
            Сумма заказа
        """
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        items = await self.order_repo.get_items_by_order_id(order_id)
        total = sum(item.price_per_unit * item.quantity for item in items)

        await self.order_repo.update_total(order, total)
        return total

    async def reserve_inventory(self, order_id: int) -> bool:
        """
        Зарезервировать товары для заказа.

        Args:
            order_id: ID заказа

        Returns:
            True если успешно

        Raises:
            ValueError: Если товаров недостаточно
        """
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        items = await self.order_repo.get_items_by_order_id(order_id)

        # Проверяем наличие
        for item in items:
            inventory = await self.inventory_repo.get_by_product_id(item.product_id)
            available_qty = inventory.quantity if inventory else 0

            if available_qty < item.quantity:
                raise ValueError(
                    f"Недостаточно товара для заказа. "
                    f"Product ID: {item.product_id}, доступно: {available_qty}"
                )

        # Резервируем (списываем) товары
        for item in items:
            await self.inventory_repo.adjust_quantity(
                product_id=item.product_id,
                quantity_change=-item.quantity,
                change_type="expense",
                reference=f"Резерв заказа №{order_id}"
            )

        return True

    async def confirm_order(self, order_id: int) -> Order:
        """
        Подтвердить заказ.

        Args:
            order_id: ID заказа

        Returns:
            Обновленный заказ
        """
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        return await self.order_repo.update_status(order, "confirmed")

    async def cancel_order(self, order_id: int) -> Order:
        """
        Отменить заказ и вернуть товары на склад.

        Args:
            order_id: ID заказа

        Returns:
            Обновленный заказ
        """
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        # Возвращаем товары на склад
        items = await self.order_repo.get_items_by_order_id(order_id)
        for item in items:
            await self.inventory_repo.adjust_quantity(
                product_id=item.product_id,
                quantity_change=item.quantity,
                change_type="adjustment",
                reference=f"Отмена заказа №{order_id}"
            )

        return await self.order_repo.update_status(order, "cancelled")
