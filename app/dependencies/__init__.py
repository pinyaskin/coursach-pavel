"""
Зависимости
"""

from app.dependencies.auth import (
    get_current_user,
    require_role,
    require_admin,
    require_manager,
    require_employee,
    require_customer_or_employee
)

__all__ = [
    "get_current_user",
    "require_role",
    "require_admin",
    "require_manager",
    "require_employee",
    "require_customer_or_employee",
]
