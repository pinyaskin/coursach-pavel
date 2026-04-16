"""
Модель поставщика (Supplier)
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Supplier(Base):
    """Поставщик товаров"""
    
    __tablename__ = "suppliers"
    
    supplier_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    contact_info = Column(String(255))
    
    # Связи
    products = relationship("Product", back_populates="supplier")
    inventory_logs = relationship("InventoryLog", back_populates="supplier")
    
    def __repr__(self):
        return f"<Supplier(id={self.supplier_id}, name={self.name})>"
