"""
Сервис для управления платежами.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment import Payment
from app.repositories.payment_repo import PaymentRepository
from app.repositories.order_repo import OrderRepository


class PaymentService:
    """Сервис для операций с платежами"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.payment_repo = PaymentRepository(db)
        self.order_repo = OrderRepository(db)

    async def create_payment(
        self,
        order_id: int,
        payment_method: str,
        amount: float = None
    ) -> Payment:
        """
        Создать платеж для заказа.

        Args:
            order_id: ID заказа
            payment_method: Способ оплаты (card, cash, online)
            amount: Сумма платежа (если не указана, берется из заказа)

        Returns:
            Созданный платеж

        Raises:
            ValueError: Если заказ не найден или уже оплачен
        """
        # Проверяем заказ
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError(f"Заказ с ID {order_id} не найден")

        # Проверяем что платеж еще не создан
        if await self.payment_repo.exists_for_order(order_id):
            raise ValueError(f"Для заказа {order_id} уже существует платеж")

        # Используем сумму из заказа если не указана
        if amount is None:
            amount = float(order.total_amount) if order.total_amount else 0.0

        payment = Payment(
            order_id=order_id,
            payment_method=payment_method,
            payment_status="pending",
            amount=amount
        )

        return await self.payment_repo.create(payment)

    async def confirm_payment(self, payment_id: int) -> Payment:
        """
        Подтвердить платеж.

        Args:
            payment_id: ID платежа

        Returns:
            Обновленный платеж

        Raises:
            ValueError: Если платеж не найден
        """
        payment = await self.payment_repo.get_by_id(payment_id)
        if not payment:
            raise ValueError(f"Платеж с ID {payment_id} не найден")

        # Обновляем статус платежа
        payment = await self.payment_repo.update_status(payment, "success")

        # Обновляем статус заказа
        order = await self.order_repo.get_by_id(payment.order_id)
        if order:
            await self.order_repo.update_status(order, "paid")

        return payment

    async def refund_payment(self, payment_id: int) -> Payment:
        """
        Вернуть платеж (возврат средств).

        Args:
            payment_id: ID платежа

        Returns:
            Обновленный платеж

        Raises:
            ValueError: Если платеж не найден или не успешен
        """
        payment = await self.payment_repo.get_by_id(payment_id)
        if not payment:
            raise ValueError(f"Платеж с ID {payment_id} не найден")

        if payment.payment_status != "success":
            raise ValueError("Можно вернуть только успешный платеж")

        payment = await self.payment_repo.update_status(payment, "refunded")

        # Обновляем статус заказа
        order = await self.order_repo.get_by_id(payment.order_id)
        if order:
            await self.order_repo.update_status(order, "cancelled")

        return payment
