"""
Модель сотрудника (Employee)
"""

from sqlalchemy import Column, Integer, String, Date
from sqlalchemy.orm import relationship

from app.database import Base


class Employee(Base):
    """Сотрудник компании"""
    
    __tablename__ = "employees"
    
    employee_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # 'manager', 'admin'
    email = Column(String(255), unique=True)
    phone = Column(String(20))
    department = Column(String(100))
    hire_date = Column(Date)
    
    # Связи
    inventory_logs = relationship("InventoryLog", foreign_keys="InventoryLog.employee_id", back_populates="employee")
    responsible_logs = relationship("InventoryLog", foreign_keys="InventoryLog.responsible_employee_id", back_populates="responsible_employee")
    shipments = relationship("Shipment", back_populates="employee")
    
    def __repr__(self):
        return f"<Employee(id={self.employee_id}, email={self.email})>"
