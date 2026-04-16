"""
Router для управления складскими остатками.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.inventory import (
    InventoryResponse,
    InventoryUpdate,
    InventoryLogCreate,
    InventoryLogResponse,
    InventoryLogListResponse
)
from app.repositories.inventory_repo import InventoryRepository
from app.repositories.product_repo import ProductRepository
from app.dependencies.auth import require_manager

router = APIRouter(prefix="/inventory", tags=["Склад"])


# Сначала специфичные routes, потом общие
@router.get("/logs")
async def get_inventory_logs(
    product_id: Optional[int] = Query(None, description="Фильтр по товару"),
    change_type: Optional[str] = Query(None, description="Фильтр по типу операции"),
    limit: int = Query(100, ge=1, le=1000, description="Лимит записей"),
    offset: int = Query(0, ge=0, description="Смещение"),
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить журнал движений товаров.

    Требуется роль manager или admin.
    """
    inventory_repo = InventoryRepository(db)
    logs, total = await inventory_repo.get_logs(
        product_id=product_id,
        change_type=change_type,
        limit=limit,
        offset=offset
    )
    
    return {
        "items": [
            {
                "log_id": log.log_id,
                "product_id": log.product_id,
                "employee_id": log.employee_id,
                "supplier_id": log.supplier_id,
                "change_type": log.change_type,
                "quantity_change": log.quantity_change,
                "event_date": log.event_date.isoformat() if log.event_date else None,
                "reference": log.reference,
                "responsible_employee_id": log.responsible_employee_id
            }
            for log in logs
        ],
        "total": total
    }


@router.post("/logs", response_model=InventoryLogResponse, status_code=status.HTTP_201_CREATED)
async def create_inventory_log(
    log_data: InventoryLogCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Записать изменение остатков в журнал.
    
    Требуется роль manager или admin.
    
    - **product_id**: ID товара
    - **change_type**: Тип операции (income, expense, adjustment)
    - **quantity_change**: Изменение количества (+/-)
    - **reference**: Номер документа (опционально)
    - **supplier_id**: ID поставщика (опционально)
    - **responsible_employee_id**: ID ответственного сотрудника (опционально)
    """
    inventory_repo = InventoryRepository(db)
    product_repo = ProductRepository(db)
    
    # Проверяем существование товара
    product = await product_repo.get_by_id(log_data.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    # Проверяем тип операции
    if log_data.change_type not in ["income", "expense", "adjustment"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный тип операции. Допустимые: income, expense, adjustment"
        )
    
    # Изменяем остатки с записью в журнал
    # Получаем ID текущего пользователя (сотрудника) из токена
    employee_id = current_user.get("employee_id")
    
    inventory, log = await inventory_repo.adjust_quantity(
        product_id=log_data.product_id,
        quantity_change=log_data.quantity_change,
        change_type=log_data.change_type,
        employee_id=employee_id,
        supplier_id=log_data.supplier_id,
        reference=log_data.reference,
        responsible_employee_id=log_data.responsible_employee_id
    )
    
    return InventoryLogResponse(
        log_id=log.log_id,
        product_id=log.product_id,
        employee_id=log.employee_id,
        supplier_id=log.supplier_id,
        change_type=log.change_type,
        quantity_change=log.quantity_change,
        event_date=log.event_date,
        reference=log.reference,
        responsible_employee_id=log.responsible_employee_id
    )


@router.get("", response_model=list[InventoryResponse])
async def get_inventory(
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить все складские остатки.
    
    Требуется роль manager или admin.
    """
    inventory_repo = InventoryRepository(db)
    inventory_list = await inventory_repo.get_all()
    
    return [
        InventoryResponse(
            inventory_id=inv.inventory_id,
            product_id=inv.product_id,
            quantity=inv.quantity,
            warehouse_location=inv.warehouse_location
        )
        for inv in inventory_list
    ]


@router.get("/{product_id}", response_model=InventoryResponse)
async def get_product_inventory(
    product_id: int,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить остатки конкретного товара.
    
    Требуется роль manager или admin.
    """
    inventory_repo = InventoryRepository(db)
    inventory = await inventory_repo.get_by_product_id(product_id)
    
    if not inventory:
        # Если запись не существует, возвращаем нулевой остаток
        return InventoryResponse(
            inventory_id=0,
            product_id=product_id,
            quantity=0,
            warehouse_location=None
        )
    
    return InventoryResponse(
        inventory_id=inventory.inventory_id,
        product_id=inventory.product_id,
        quantity=inventory.quantity,
        warehouse_location=inventory.warehouse_location
    )


@router.put("/{product_id}", response_model=InventoryResponse)
async def update_inventory(
    product_id: int,
    inventory_data: InventoryUpdate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить остатки товара.
    
    Требуется роль manager или admin.
    
    - **quantity**: Новое количество
    - **warehouse_location**: Местоположение на складе
    """
    inventory_repo = InventoryRepository(db)
    product_repo = ProductRepository(db)
    
    # Проверяем существование товара
    product = await product_repo.get_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    # Получаем или создаем запись об остатках
    inventory = await inventory_repo.get_or_create(product_id)
    
    # Обновляем поля
    update_data = inventory_data.model_dump(exclude_unset=True)
    if "quantity" in update_data:
        inventory.quantity = update_data["quantity"]
    if "warehouse_location" in update_data:
        inventory.warehouse_location = update_data["warehouse_location"]
    
    await db.commit()
    await db.refresh(inventory)
    
    return InventoryResponse(
        inventory_id=inventory.inventory_id,
        product_id=inventory.product_id,
        quantity=inventory.quantity,
        warehouse_location=inventory.warehouse_location
    )
