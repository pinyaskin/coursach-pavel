"""
Репозиторий для работы с покупателями.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer


class CustomerRepository:
    """Репозиторий для операций с покупателями"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_email(self, email: str) -> Optional[Customer]:
        """
        Получить покупателя по email.
        
        Args:
            email: Email покупателя
            
        Returns:
            Customer или None
        """
        result = await self.session.execute(
            select(Customer).where(Customer.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Получить покупателя по ID.
        
        Args:
            customer_id: ID покупателя
            
        Returns:
            Customer или None
        """
        result = await self.session.execute(
            select(Customer).where(Customer.customer_id == customer_id)
        )
        return result.scalar_one_or_none()
    
    async def create(self, customer: Customer) -> Customer:
        """
        Создать покупателя.
        
        Args:
            customer: Объект покупателя
            
        Returns:
            Созданный покупатель
        """
        self.session.add(customer)
        await self.session.commit()
        await self.session.refresh(customer)
        return customer
    
    async def exists(self, email: str) -> bool:
        """
        Проверить существование покупателя по email.
        
        Args:
            email: Email для проверки
            
        Returns:
            True если существует
        """
        customer = await self.get_by_email(email)
        return customer is not None
