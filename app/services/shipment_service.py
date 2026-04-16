"""
Сервис для управления отгрузками.
"""

from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.shipment import Shipment
from app.repositories.shipment_repo import ShipmentRepository
from app.repositories.order_repo import OrderRepository


class ShipmentService:
    """Сервис для операций с отгрузками"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.shipment_repo = ShipmentRepository(db)
        self.order_repo = OrderRepository(db)

    async def create_shipment(
        self,
        order_id: int,
        carrier: str,
        tracking_number: str = None,
        estimated_delivery: datetime = None,
        employee_id: int = None
    ) -> Shipment:
        """
        Создать отгрузку для заказа.

        Args:
            order_id: ID заказа
            carrier: Транспортная компания
            tracking_number: Трекер-номер
            estimated_delivery: Планируемая дата доставки
            employee_id: ID сотрудника, создавшего отгрузку

        Returns:
            Созданная отгрузка

        Raises:
            ValueError: Если заказ не найден или уже отгружен
        """
        # Проверяем заказ
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        # Проверяем что отгрузка еще не создана
        if await self.shipment_repo.exists_for_order(order_id):
            raise ValueError(f"Для заказа {order_id} уже существует отгрузка")

        shipment = Shipment(
            order_id=order_id,
            carrier=carrier,
            tracking_number=tracking_number,
            estimated_delivery=estimated_delivery,
            employee_id=employee_id,
            status="pending",
            shipped_date=datetime.now()
        )

        return await self.shipment_repo.create(shipment)

    async def update_shipment(
        self,
        shipment_id: int,
        carrier: str = None,
        tracking_number: str = None,
        estimated_delivery: datetime = None
    ) -> Shipment:
        """
        Обновить отгрузку.

        Args:
            shipment_id: ID отгрузки
            carrier: Транспортная компания
            tracking_number: Трекер-номер
            estimated_delivery: Планируемая дата доставки

        Returns:
            Обновленная отгрузка

        Raises:
            ValueError: Если отгрузка не найдена
        """
        shipment = await self.shipment_repo.get_by_id(shipment_id)
        if not shipment:
            raise ValueError(f"Отгрузка с ID {shipment_id} не найдена")

        update_data = {}
        if carrier is not None:
            update_data["carrier"] = carrier
        if tracking_number is not None:
            update_data["tracking_number"] = tracking_number
        if estimated_delivery is not None:
            update_data["estimated_delivery"] = estimated_delivery

        return await self.shipment_repo.update(shipment, **update_data)

    async def update_shipment_status(self, shipment_id: int, status: str) -> Shipment:
        """
        Обновить статус отгрузки.

        Args:
            shipment_id: ID отгрузки
            status: Новый статус

        Returns:
            Обновленная отгрузка

        Raises:
            ValueError: Если отгрузка не найдена или статус некорректен
        """
        shipment = await self.shipment_repo.get_by_id(shipment_id)
        if not shipment:
            raise ValueError(f"Отгрузка с ID {shipment_id} не найдена")

        valid_statuses = ["pending", "shipped", "in_transit", "delivered", "returned"]
        if status not in valid_statuses:
            raise ValueError(f"Неверный статус. Допустимые: {', '.join(valid_statuses)}")

        # Если статус delivered, устанавливаем фактическую дату доставки
        if status == "delivered":
            shipment.actual_delivery = datetime.now()
            await self.db.commit()

        # Обновляем статус заказа если отгрузка доставлена
        if status == "delivered":
            order = await self.order_repo.get_by_id(shipment.order_id)
            if order:
                await self.order_repo.update_status(order, "delivered")

        return await self.shipment_repo.update_status(shipment, status)
