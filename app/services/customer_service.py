"""
Сервис для работы с покупателями.
"""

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
            ValueError: Если email уже занят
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
