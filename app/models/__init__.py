"""
Модели данных SQLAlchemy.
Импортируются здесь для удобства использования.
"""

from app.database import Base

# Импорт всех моделей для регистрации в Base.metadata
from app.models.customer import Customer
from app.models.address import Address
from app.models.employee import Employee
from app.models.supplier import Supplier
from app.models.category import Category
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.inventory_log import InventoryLog
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.payment import Payment
from app.models.shipment import Shipment
from app.models.review import Review
from app.models.wishlist import Wishlist

__all__ = [
    "Base",
    "Customer",
    "Address",
    "Employee",
    "Supplier",
    "Category",
    "Product",
    "Inventory",
    "InventoryLog",
    "Order",
    "OrderItem",
    "Payment",
    "Shipment",
    "Review",
    "Wishlist",
]
