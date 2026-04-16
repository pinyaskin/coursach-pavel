"""
Router для управления сотрудниками (админка).
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.repositories.employee_repo import EmployeeRepository
from app.dependencies.auth import require_admin

router = APIRouter(prefix="/employees", tags=["Сотрудники (Админка)"])


@router.get("", response_model=list[EmployeeResponse])
async def get_employees(
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список сотрудников.
    
    Требуется роль admin.
    """
    employee_repo = EmployeeRepository(db)
    offset = (page - 1) * page_size
    employees, _ = await employee_repo.get_all(limit=page_size, offset=offset)
    
    return [
        EmployeeResponse(
            employee_id=e.employee_id,
            full_name=e.full_name,
            role=e.role,
            email=e.email,
            phone=e.phone,
            department=e.department,
            hire_date=e.hire_date
        )
        for e in employees
    ]


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
    employee_data: EmployeeCreate,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать сотрудника.
    
    Требуется роль admin.
    
    - **full_name**: ФИО сотрудника
    - **role**: Роль (manager, admin)
    - **email**: Email (опционально)
    - **phone**: Телефон (опционально)
    - **department**: Отдел (опционально)
    - **hire_date**: Дата приема на работу (опционально)
    """
    employee_repo = EmployeeRepository(db)
    
    # Проверяем уникальность email
    if employee_data.email and await employee_repo.email_exists(employee_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email уже занят"
        )
    
    from app.models.employee import Employee
    employee = Employee(
        full_name=employee_data.full_name,
        role=employee_data.role,
        email=employee_data.email,
        phone=employee_data.phone,
        department=employee_data.department,
        hire_date=employee_data.hire_date
    )
    
    created_employee = await employee_repo.create(employee)
    
    return EmployeeResponse(
        employee_id=created_employee.employee_id,
        full_name=created_employee.full_name,
        role=created_employee.role,
        email=created_employee.email,
        phone=created_employee.phone,
        department=created_employee.department,
        hire_date=created_employee.hire_date
    )


@router.get("/{employee_id}", response_model=EmployeeResponse)
async def get_employee(
    employee_id: int,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали сотрудника.
    
    Требуется роль admin.
    """
    employee_repo = EmployeeRepository(db)
    employee = await employee_repo.get_by_id(employee_id)
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сотрудник не найден"
        )
    
    return EmployeeResponse(
        employee_id=employee.employee_id,
        full_name=employee.full_name,
        role=employee.role,
        email=employee.email,
        phone=employee.phone,
        department=employee.department,
        hire_date=employee.hire_date
    )


@router.put("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить сотрудника.
    
    Требуется роль admin.
    """
    employee_repo = EmployeeRepository(db)
    employee = await employee_repo.get_by_id(employee_id)
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сотрудник не найден"
        )
    
    # Проверяем уникальность email если он меняется
    if employee_data.email and employee.email != employee_data.email:
        if await employee_repo.email_exists(employee_data.email, exclude_id=employee_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email уже занят"
            )
    
    update_data = {}
    if employee_data.full_name is not None:
        update_data["full_name"] = employee_data.full_name
    if employee_data.role is not None:
        update_data["role"] = employee_data.role
    if employee_data.email is not None:
        update_data["email"] = employee_data.email
    if employee_data.phone is not None:
        update_data["phone"] = employee_data.phone
    if employee_data.department is not None:
        update_data["department"] = employee_data.department
    if employee_data.hire_date is not None:
        update_data["hire_date"] = employee_data.hire_date
    
    updated_employee = await employee_repo.update(employee, **update_data)
    
    return EmployeeResponse(
        employee_id=updated_employee.employee_id,
        full_name=updated_employee.full_name,
        role=updated_employee.role,
        email=updated_employee.email,
        phone=updated_employee.phone,
        department=updated_employee.department,
        hire_date=updated_employee.hire_date
    )


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(
    employee_id: int,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить сотрудника.
    
    Требуется роль admin.
    """
    employee_repo = EmployeeRepository(db)
    employee = await employee_repo.get_by_id(employee_id)
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сотрудник не найден"
        )
    
    await employee_repo.delete(employee)
