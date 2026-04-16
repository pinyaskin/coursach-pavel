"""
Репозитории
"""

from app.repositories.customer_repo import CustomerRepository
from app.repositories.employee_repo import EmployeeRepository

__all__ = [
    "CustomerRepository",
    "EmployeeRepository",
]
