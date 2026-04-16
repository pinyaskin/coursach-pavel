"""
Router для управления адресами покупателей.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.address import AddressCreate, AddressUpdate, AddressResponse
from app.repositories.address_repo import AddressRepository
from app.dependencies.auth import get_current_customer

router = APIRouter(prefix="/addresses", tags=["Адреса"])


@router.get("", response_model=list[AddressResponse])
async def get_addresses(
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список адресов текущего покупателя.
    
    Требуется аутентификация покупателя.
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    repo = AddressRepository(db)
    addresses = await repo.get_by_customer(customer.customer_id)
    return addresses


@router.post("", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
async def create_address(
    address_data: AddressCreate,
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Добавить новый адрес.
    
    - **city**: Город
    - **street**: Улица
    - **house**: Дом
    - **apartment**: Квартира (опционально)
    - **postal_code**: Почтовый индекс (опционально)
    - **country**: Страна (опционально)
    - **address_type**: Тип адреса (delivery или payment)
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    repo = AddressRepository(db)
    address = Address(
        customer_id=customer.customer_id,
        **address_data.model_dump()
    )
    
    created = await repo.create(address)
    return created


@router.get("/{address_id}", response_model=AddressResponse)
async def get_address(
    address_id: int,
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали адреса по ID.
    
    Требуется аутентификация покупателя.
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    repo = AddressRepository(db)
    # Проверяем что адрес принадлежит покупателю
    exists = await repo.exists(address_id, customer.customer_id)
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Адрес не найден или не принадлежит вам"
        )
    
    address = await repo.get_by_id(address_id)
    return address


@router.put("/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: int,
    address_data: AddressUpdate,
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить адрес.
    
    - **city**: Город (опционально)
    - **street**: Улица (опционально)
    - **house**: Дом (опционально)
    - **apartment**: Квартира (опционально)
    - **postal_code**: Почтовый индекс (опционально)
    - **country**: Страна (опционально)
    - **address_type**: Тип адреса (опционально)
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    repo = AddressRepository(db)
    # Проверяем что адрес принадлежит покупателю
    exists = await repo.exists(address_id, customer.customer_id)
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Адрес не найден или не принадлежит вам"
        )
    
    address = await repo.get_by_id(address_id)
    
    # Обновляем только указанные поля
    update_data = address_data.model_dump(exclude_unset=True)
    updated = await repo.update(address, **update_data)
    return updated


@router.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(
    address_id: int,
    current_customer: dict = Depends(get_current_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить адрес.
    
    Требуется аутентификация покупателя.
    """
    customer = current_customer.get("customer")
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Покупатель не найден"
        )
    
    repo = AddressRepository(db)
    # Проверяем что адрес принадлежит покупателю
    exists = await repo.exists(address_id, customer.customer_id)
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Адрес не найден или не принадлежит вам"
        )
    
    address = await repo.get_by_id(address_id)
    await repo.delete(address)
    
    return None


# Импортируем Address здесь чтобы избежать циклического импорта
from app.models.address import Address  # noqa: E402
