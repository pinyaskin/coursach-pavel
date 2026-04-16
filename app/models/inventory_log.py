"""
Модель журнала движения товаров (InventoryLog)
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class InventoryLog(Base):
    """Журнал изменений остатков товаров"""
    
    __tablename__ = "inventory_logs"
    
    log_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, index=True)
    employee_id = Column(Integer, ForeignKey("employees.employee_id"))
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"))
    change_type = Column(String(50), nullable=False)  # 'income', 'expense', 'adjustment'
    quantity_change = Column(Integer, nullable=False)
    event_date = Column(DateTime(timezone=True), server_default=func.now())
    reference = Column(String(255))  # Номер документа (заказ, накладная)
    responsible_employee_id = Column(Integer, ForeignKey("employees.employee_id"))
    
    # Связи
    product = relationship("Product", back_populates="inventory_logs")
    employee = relationship("Employee", foreign_keys=[employee_id], back_populates="inventory_logs")
    supplier = relationship("Supplier", back_populates="inventory_logs")
    responsible_employee = relationship("Employee", foreign_keys=[responsible_employee_id], back_populates="responsible_logs")
    
    def __repr__(self):
        return f"<InventoryLog(id={self.log_id}, type={self.change_type})>"
