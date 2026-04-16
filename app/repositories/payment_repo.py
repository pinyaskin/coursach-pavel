"""
Репозиторий для работы с платежами.
"""

from typing import List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.payment import Payment


class PaymentRepository:
    """Репозиторий для операций с платежами"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, payment_id: int) -> Optional[Payment]:
        """
        Получить платеж по ID.

        Args:
            payment_id: ID платежа

        Returns:
            Payment или None
        """
        result = await self.session.execute(
            select(Payment)
            .options(selectinload(Payment.order))
            .where(Payment.payment_id == payment_id)
        )
        return result.scalar_one_or_none()

    async def get_by_order_id(self, order_id: int) -> Optional[Payment]:
        """
        Получить платеж по ID заказа.

        Args:
            order_id: ID заказа

        Returns:
            Payment или None
        """
        result = await self.session.execute(
            select(Payment)
            .options(selectinload(Payment.order))
            .where(Payment.order_id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Payment], int]:
        """
        Получить все платежи.

        Args:
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список платежей, общее количество)
        """
        count_result = await self.session.execute(select(func.count()).select_from(Payment))
        total = count_result.scalar()

        query = (
            select(Payment)
            .options(selectinload(Payment.order))
            .order_by(Payment.payment_date.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        payments = list(result.scalars().all())

        return payments, total

    async def create(self, payment: Payment) -> Payment:
        """
        Создать платеж.

        Args:
            payment: Объект платежа

        Returns:
            Созданный платеж
        """
        self.session.add(payment)
        await self.session.commit()
        await self.session.refresh(payment)
        return payment

    async def update_status(self, payment: Payment, status: str) -> Payment:
        """
        Обновить статус платежа.

        Args:
            payment: Объект платежа
            status: Новый статус

        Returns:
            Обновленный платеж
        """
        payment.payment_status = status
        await self.session.commit()
        await self.session.refresh(payment)
        return payment

    async def exists_for_order(self, order_id: int) -> bool:
        """
        Проверить существует ли платеж для заказа.

        Args:
            order_id: ID заказа

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Payment).where(Payment.order_id == order_id)
        )
        return result.scalar_one_or_none() is not None
