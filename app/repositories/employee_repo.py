"""
Репозиторий для работы с сотрудниками.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.employee import Employee


class EmployeeRepository:
    """Репозиторий для операций с сотрудниками"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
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
