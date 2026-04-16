"""
Модель отгрузки (Shipment)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Shipment(Base):
    """Отгрузка заказа"""
    
    __tablename__ = "shipments"
    
    shipment_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), unique=True, nullable=False, index=True)
    employee_id = Column(Integer, ForeignKey("employees.employee_id"))
    carrier = Column(String(100))  # Транспортная компания
    tracking_number = Column(String(100))
    status = Column(String(50), default="pending")  # pending, shipped, in_transit, delivered, returned
    shipped_date = Column(DateTime(timezone=True))
    estimated_delivery = Column(DateTime(timezone=True))
    actual_delivery = Column(DateTime(timezone=True))
    
    # Связи
    order = relationship("Order", back_populates="shipment")
    employee = relationship("Employee", back_populates="shipments")
    
    def __repr__(self):
        return f"<Shipment(id={self.shipment_id}, status={self.status})>"
