"""
Репозиторий для работы с сотрудниками.
"""

from typing import List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.employee import Employee


class EmployeeRepository:
    """Репозиторий для операций с сотрудниками"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, employee_id: int) -> Optional[Employee]:
        """
        Получить сотрудника по ID.

        Args:
            employee_id: ID сотрудника

        Returns:
            Employee или None
        """
        result = await self.session.execute(
            select(Employee).where(Employee.employee_id == employee_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[Employee]:
        """
        Получить сотрудника по email.

        Args:
            email: Email сотрудника

        Returns:
            Employee или None
        """
        result = await self.session.execute(
            select(Employee).where(Employee.email == email)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Employee], int]:
        """
        Получить всех сотрудников.

        Args:
            limit: Лимит записей
            offset: Смещение

        Returns:
            Кортеж (список сотрудников, общее количество)
        """
        count_result = await self.session.execute(select(func.count()).select_from(Employee))
        total = count_result.scalar()

        query = (
            select(Employee)
            .order_by(Employee.employee_id)
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)
        employees = list(result.scalars().all())

        return employees, total

    async def create(self, employee: Employee) -> Employee:
        """
        Создать сотрудника.

        Args:
            employee: Объект сотрудника

        Returns:
            Созданный сотрудник
        """
        self.session.add(employee)
        await self.session.commit()
        await self.session.refresh(employee)
        return employee

    async def update(self, employee: Employee, **kwargs) -> Employee:
        """
        Обновить сотрудника.

        Args:
            employee: Объект сотрудника
            **kwargs: Поля для обновления

        Returns:
            Обновленный сотрудник
        """
        for key, value in kwargs.items():
            if hasattr(employee, key):
                setattr(employee, key, value)
        
        await self.session.commit()
        await self.session.refresh(employee)
        return employee

    async def delete(self, employee: Employee) -> None:
        """
        Удалить сотрудника.

        Args:
            employee: Объект сотрудника
        """
        await self.session.delete(employee)
        await self.session.commit()

    async def email_exists(self, email: str, exclude_id: int = None) -> bool:
        """
        Проверить существует ли email.

        Args:
            email: Email для проверки
            exclude_id: Исключить сотрудника с этим ID

        Returns:
            True если существует
        """
        query = select(Employee).where(Employee.email == email)
        if exclude_id:
            query = query.where(Employee.employee_id != exclude_id)
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
