"""
Router для управления профилем покупателя.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.customer import CustomerResponse, CustomerUpdate, CustomerProfileResponse
from app.repositories.customer_repo import CustomerRepository
from app.services.customer_service import CustomerService
from app.dependencies.auth import get_current_customer

router = APIRouter(prefix="/customers", tags=["Покупатели"])


@router.get("/me", response_model=CustomerProfileResponse)
async def get_current_customer_profile(
    current_customer: dict = Depends(get_current_customer)
):
    """
    Получить профиль текущего покупателя.
    
    Требуется аутентификация покупателя.
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    return CustomerProfileResponse(
        customer_id=customer.customer_id,
        email=customer.email,
        full_name=customer.full_name,
        phone=customer.phone,
        registration_date=customer.registration_date
    )


@router.put("/me", response_model=CustomerResponse)
async def update_current_customer_profile(
    update_data: CustomerUpdate,
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить профиль текущего покупателя.
    
    - **full_name**: Новое ФИО (опционально)
    - **phone**: Новый телефон (опционально)
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    customer_repo = CustomerRepository(db)
    customer_service = CustomerService(customer_repo)
    
    updated_customer = await customer_service.update_customer(
        customer_id=customer.customer_id,
        full_name=update_data.full_name,
        phone=update_data.phone
    )
    
    if not updated_customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    return CustomerResponse(
        customer_id=updated_customer.customer_id,
        email=updated_customer.email,
        full_name=updated_customer.full_name,
        phone=updated_customer.phone
    )
