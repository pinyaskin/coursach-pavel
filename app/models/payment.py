"""
Модель платежа (Payment)
"""

from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Payment(Base):
    """Платёж за заказ"""
    
    __tablename__ = "payments"
    
    payment_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), unique=True, nullable=False, index=True)
    payment_method = Column(String(50), nullable=False)  # card, cash, online
    payment_status = Column(String(50), default="pending")  # pending, success, failed, refunded
    payment_date = Column(DateTime(timezone=True), server_default=func.now())
    amount = Column(Numeric(10, 2), nullable=False)
    
    # Связи
    order = relationship("Order", back_populates="payment")
    
    def __repr__(self):
        return f"<Payment(id={self.payment_id}, status={self.payment_status})>"
