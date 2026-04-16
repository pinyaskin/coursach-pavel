"""
Модель товара (Product)
"""

from sqlalchemy import Column, Integer, String, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Product(Base):
    """Товар в каталоге"""
    
    __tablename__ = "products"
    
    product_id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String)
    price = Column(Numeric(10, 2), nullable=False)
    weight = Column(Numeric(8, 3))
    brand = Column(String(100))
    is_active = Column(Boolean, default=True)
    
    # Внешние ключи
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"))
    category_id = Column(Integer, ForeignKey("categories.category_id"))
    
    # Связи
    supplier = relationship("Supplier", back_populates="products")
    category = relationship("Category", back_populates="products")
    inventory = relationship("Inventory", back_populates="product", uselist=False, cascade="all, delete-orphan")
    inventory_logs = relationship("InventoryLog", back_populates="product")
    order_items = relationship("OrderItem", back_populates="product")
    reviews = relationship("Review", back_populates="product", cascade="all, delete-orphan")
    wishlist_items = relationship("Wishlist", back_populates="product", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Product(id={self.product_id}, name={self.name})>"
