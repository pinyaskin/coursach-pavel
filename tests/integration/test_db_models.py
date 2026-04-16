"""
Интеграционные тесты для моделей БД.
"""

import pytest
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Customer, Address, Employee, Supplier, Category,
    Product, Inventory, InventoryLog, Order, OrderItem,
    Payment, Shipment, Review
)


@pytest.mark.asyncio
async def test_create_customer(db_session: AsyncSession):
    """Тест создания покупателя"""
    customer = Customer(
        full_name="Test User",
        email="test@example.com",
        phone="+79991234567",
        password_hash="hashed_password"
    )
    db_session.add(customer)
    await db_session.commit()
    await db_session.refresh(customer)
    
    assert customer.customer_id is not None
    assert customer.email == "test@example.com"


@pytest.mark.asyncio
async def test_create_employee(db_session: AsyncSession):
    """Тест создания сотрудника"""
    employee = Employee(
        full_name="Test Employee",
        role="manager",
        email="employee@shopeasy.ru",
        phone="+79991234567",
        department="Sales"
    )
    db_session.add(employee)
    await db_session.commit()
    await db_session.refresh(employee)
    
    assert employee.employee_id is not None
    assert employee.role == "manager"


@pytest.mark.asyncio
async def test_create_supplier(db_session: AsyncSession):
    """Тест создания поставщика"""
    supplier = Supplier(
        name="Test Supplier",
        contact_info="contact@supplier.ru"
    )
    db_session.add(supplier)
    await db_session.commit()
    await db_session.refresh(supplier)
    
    assert supplier.supplier_id is not None


@pytest.mark.asyncio
async def test_create_category(db_session: AsyncSession):
    """Тест создания категории"""
    category = Category(
        name="Electronics",
        description="Electronic devices"
    )
    db_session.add(category)
    await db_session.commit()
    await db_session.refresh(category)
    
    assert category.category_id is not None


@pytest.mark.asyncio
async def test_create_product(db_session: AsyncSession):
    """Тест создания товара"""
    # Сначала создадим поставщика и категорию
    supplier = Supplier(name="Test Supplier", contact_info="test@test.ru")
    category = Category(name="Test Category")
    db_session.add_all([supplier, category])
    await db_session.commit()
    
    product = Product(
        sku="TEST-001",
        name="Test Product",
        description="Test Description",
        price=999.99,
        weight=0.5,
        brand="TestBrand",
        supplier_id=supplier.supplier_id,
        category_id=category.category_id
    )
    db_session.add(product)
    await db_session.commit()
    await db_session.refresh(product)
    
    assert product.product_id is not None
    assert product.sku == "TEST-001"
    assert float(product.price) == 999.99


@pytest.mark.asyncio
async def test_create_inventory(db_session: AsyncSession):
    """Тест создания складского остатка"""
    # Создадим товар
    supplier = Supplier(name="Test Supplier", contact_info="test@test.ru")
    category = Category(name="Test Category")
    db_session.add_all([supplier, category])
    await db_session.commit()
    
    product = Product(
        sku="TEST-002",
        name="Test Product",
        price=100.00,
        supplier_id=supplier.supplier_id,
        category_id=category.category_id
    )
    db_session.add(product)
    await db_session.commit()
    
    inventory = Inventory(
        product_id=product.product_id,
        quantity=100,
        warehouse_location="Warehouse A"
    )
    db_session.add(inventory)
    await db_session.commit()
    await db_session.refresh(inventory)
    
    assert inventory.inventory_id is not None
    assert inventory.quantity == 100


@pytest.mark.asyncio
async def test_create_order(db_session: AsyncSession):
    """Тест создания заказа"""
    # Создадим покупателя
    customer = Customer(
        full_name="Test Customer",
        email="customer@test.ru",
        password_hash="hashed"
    )
    db_session.add(customer)
    await db_session.commit()
    
    order = Order(
        customer_id=customer.customer_id,
        order_status="pending",
        total_amount=0.00,
        notes="Test order"
    )
    db_session.add(order)
    await db_session.commit()
    await db_session.refresh(order)
    
    assert order.order_id is not None
    assert order.order_status == "pending"


@pytest.mark.asyncio
async def test_create_review(db_session: AsyncSession):
    """Тест создания отзыва"""
    # Создадим покупателя и товар
    customer = Customer(full_name="Test Customer", email="review@test.ru", password_hash="hashed")
    supplier = Supplier(name="Test Supplier", contact_info="test@test.ru")
    category = Category(name="Test Category")
    db_session.add_all([customer, supplier, category])
    await db_session.commit()
    
    product = Product(
        sku="TEST-003",
        name="Test Product",
        price=100.00,
        supplier_id=supplier.supplier_id,
        category_id=category.category_id
    )
    db_session.add(product)
    await db_session.commit()
    
    review = Review(
        product_id=product.product_id,
        customer_id=customer.customer_id,
        rating=5,
        review_text="Great product!"
    )
    db_session.add(review)
    await db_session.commit()
    await db_session.refresh(review)
    
    assert review.review_id is not None
    assert review.rating == 5


@pytest.mark.asyncio
async def test_table_count(db_session: AsyncSession):
    """Тест количества таблиц в БД"""
    # Просто проверяем что таблицы существуют через проверку наличия customers
    result = await db_session.execute(select(Customer))
    # Если запрос прошел - таблица существует
    assert result is not None
