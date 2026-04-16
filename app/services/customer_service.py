"""
Сервис для работы с покупателями.
"""

from typing import Optional

from app.models.customer import Customer
from app.repositories.customer_repo import CustomerRepository
from app.utils.security import hash_password


class CustomerService:
    """Сервис для операций с покупателями"""

    def __init__(self, customer_repo: CustomerRepository):
        self.customer_repo = customer_repo

    async def register(self, email: str, password: str, full_name: str, phone: str = None) -> Customer:
        """
        Регистрация нового покупателя.

        Args:
            email: Email
            password: Пароль
            full_name: ФИО
            phone: Телефон (опционально)

        Returns:
            Созданный покупатель

        Raises:
            ValueError: Если email уже зарегистрирован
        """
        # Проверяем существование
        existing = await self.customer_repo.get_by_email(email)
        if existing:
            raise ValueError("Email уже зарегистрирован")

        # Создаем покупателя
        customer = Customer(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            phone=phone
        )

        return await self.customer_repo.create(customer)

    async def get_customer(self, customer_id: int) -> Optional[Customer]:
        """
        Получить покупателя по ID.

        Args:
            customer_id: ID покупателя

        Returns:
            Customer или None
        """
        return await self.customer_repo.get_by_id(customer_id)

    async def update_customer(
        self,
        customer_id: int,
        full_name: Optional[str] = None,
        phone: Optional[str] = None
    ) -> Optional[Customer]:
        """
        Обновить данные покупателя.

        Args:
            customer_id: ID покупателя
            full_name: Новое ФИО (опционально)
            phone: Новый телефон (опционально)

        Returns:
            Обновленный Customer или None
        """
        customer = await self.customer_repo.get_by_id(customer_id)
        if not customer:
            return None

        if full_name is not None:
            customer.full_name = full_name
        if phone is not None:
            customer.phone = phone

        await self.customer_repo.session.commit()
        await self.customer_repo.session.refresh(customer)
        return customer
