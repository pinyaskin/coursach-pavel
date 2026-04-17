"""
Скрипт для создания тестовых пользователей.
Запускается внутри контейнера или локально.
"""

import asyncio
import os
import sys

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from datetime import date

# Настройки
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://shopeasy:shopeasy_password@localhost:5432/shopeasy")

# Тестовые пользователи
TEST_USERS = [
    # Покупатели
    {
        "email": "customer@test.ru",
        "password": "customer123",
        "full_name": "Иванов Иван Иванович",
        "phone": "+7 (999) 123-45-67",
        "type": "customer"
    },
    {
        "email": "user@example.com",
        "password": "password123",
        "full_name": "Петров Пётр Петрович",
        "phone": "+7 (999) 987-65-43",
        "type": "customer"
    },
    # Сотрудники (данные для входа в config.yaml, профили в БД)
    {
        "email": "admin@shopeasy.ru",
        "full_name": "Администратор Системы",
        "phone": "+7 (999) 000-00-00",
        "type": "employee",
        "role": "admin",
        "department": "IT"
    },
    {
        "email": "manager@shopeasy.ru",
        "full_name": "Сидорова Анна Сергеевна",
        "phone": "+7 (999) 111-22-33",
        "type": "employee",
        "role": "manager",
        "department": "Продажи"
    },
]


async def create_test_users():
    """Создание тестовых пользователей"""
    
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
    
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        for user in TEST_USERS:
            email = user["email"]
            
            if user["type"] == "customer":
                # Проверяем, существует ли уже покупатель
                result = await session.execute(
                    text("SELECT customer_id FROM customers WHERE email = :email"),
                    {"email": email}
                )
                existing = result.scalar_one_or_none()
                
                if not existing:
                    password_hash = pwd_context.hash(user["password"])
                    await session.execute(
                        text("""
                            INSERT INTO customers (email, password_hash, full_name, phone)
                            VALUES (:email, :password_hash, :full_name, :phone)
                        """),
                        {
                            "email": email,
                            "password_hash": password_hash,
                            "full_name": user["full_name"],
                            "phone": user["phone"]
                        }
                    )
                    print(f"✅ Покупатель создан: {email} / {user['password']}")
                else:
                    print(f"⚠️  Покупатель уже существует: {email}")
                    
            else:  # employee
                # Проверяем, существует ли уже сотрудник
                result = await session.execute(
                    text("SELECT employee_id FROM employees WHERE email = :email"),
                    {"email": email}
                )
                existing = result.scalar_one_or_none()
                
                if not existing:
                    await session.execute(
                        text("""
                            INSERT INTO employees (email, full_name, role, phone, department, hire_date)
                            VALUES (:email, :full_name, :role, :phone, :department, :hire_date)
                        """),
                        {
                            "email": email,
                            "full_name": user["full_name"],
                            "role": user["role"],
                            "phone": user.get("phone"),
                            "department": user.get("department", "General"),
                            "hire_date": date.today()
                        }
                    )
                    print(f"✅ Сотрудник создан: {email} (role: {user['role']})")
                else:
                    print(f"⚠️  Сотрудник уже существует: {email}")
        
        await session.commit()
        print("\n🎉 Готово! Тестовые пользователи созданы.")
    
    await engine.dispose()


if __name__ == "__main__":
    print("🚀 Создание тестовых пользователей...\n")
    asyncio.run(create_test_users())
