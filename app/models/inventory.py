"""
Модель складских остатков (Inventory)
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Inventory(Base):
    """Складские остатки товара"""
    
    __tablename__ = "inventory"
    
    inventory_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), unique=True, nullable=False, index=True)
    quantity = Column(Integer, default=0, nullable=False)
    warehouse_location = Column(String(100))
    
    # Связи
    product = relationship("Product", back_populates="inventory")
    
    def __repr__(self):
        return f"<Inventory(product_id={self.product_id}, quantity={self.quantity})>"
