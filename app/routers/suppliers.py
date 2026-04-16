"""
Router для управления поставщиками.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.supplier import SupplierCreate, SupplierUpdate, SupplierResponse
from app.repositories.supplier_repo import SupplierRepository
from app.dependencies.auth import require_manager, require_admin

router = APIRouter(prefix="/suppliers", tags=["Поставщики"])


@router.get("", response_model=list[SupplierResponse])
async def get_suppliers(
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список всех поставщиков.
    
    Требуется роль manager или admin.
    """
    repo = SupplierRepository(db)
    suppliers = await repo.get_all()
    return suppliers


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
async def create_supplier(
    supplier_data: SupplierCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать поставщика.
    
    Требуется роль manager или admin.
    
    - **name**: Название поставщика
    - **contact_info**: Контактная информация (опционально)
    """
    repo = SupplierRepository(db)
    supplier = Supplier(
        name=supplier_data.name,
        contact_info=supplier_data.contact_info
    )
    
    created = await repo.create(supplier)
    return SupplierResponse(
        supplier_id=created.supplier_id,
        name=created.name,
        contact_info=created.contact_info
    )


@router.get("/{supplier_id}", response_model=SupplierResponse)
async def get_supplier(
    supplier_id: int,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить поставщика по ID.
    
    Требуется роль manager или admin.
    """
    repo = SupplierRepository(db)
    supplier = await repo.get_by_id(supplier_id)
    
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Поставщик не найден"
        )
    
    return SupplierResponse(
        supplier_id=supplier.supplier_id,
        name=supplier.name,
        contact_info=supplier.contact_info
    )


@router.put("/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить поставщика.
    
    Требуется роль manager или admin.
    
    - **name**: Название поставщика (опционально)
    - **contact_info**: Контактная информация (опционально)
    """
    repo = SupplierRepository(db)
    supplier = await repo.get_by_id(supplier_id)
    
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Поставщик не найден"
        )
    
    # Обновляем только указанные поля
    update_data = supplier_data.model_dump(exclude_unset=True)
    updated = await repo.update(supplier, **update_data)
    
    return SupplierResponse(
        supplier_id=updated.supplier_id,
        name=updated.name,
        contact_info=updated.contact_info
    )


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_supplier(
    supplier_id: int,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить поставщика.
    
    Требуется роль admin.
    """
    repo = SupplierRepository(db)
    supplier = await repo.get_by_id(supplier_id)
    
    if not supplier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Поставщик не найден"
        )
    
    await repo.delete(supplier)
    return None


# Импортируем Supplier здесь чтобы избежать циклического импорта
from app.models.supplier import Supplier  # noqa: E402
