"""
Модель адреса (Address)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class Address(Base):
    """Адрес покупателя (доставка/оплата)"""
    
    __tablename__ = "addresses"
    
    address_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False, index=True)
    country = Column(String(100))
    city = Column(String(100), nullable=False)
    street = Column(String(255), nullable=False)
    house = Column(String(20), nullable=False)
    apartment = Column(String(20))
    postal_code = Column(String(20))
    address_type = Column(String(20), nullable=False)  # 'delivery' или 'payment'
    
    # Связи
    customer = relationship("Customer", back_populates="addresses")
    
    # Проверка типа адреса
    __table_args__ = (
        CheckConstraint("address_type IN ('delivery', 'payment')", name="check_address_type"),
    )
    
    def __repr__(self):
        return f"<Address(id={self.address_id}, city={self.city})>"
