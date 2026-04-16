"""
Router для управления отгрузками.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.shipment import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentUpdateStatus,
    ShipmentResponse
)
from app.repositories.shipment_repo import ShipmentRepository
from app.services.shipment_service import ShipmentService
from app.dependencies.auth import require_manager, get_current_user

router = APIRouter(prefix="/shipments", tags=["Отгрузки"])


@router.get("", response_model=list[ShipmentResponse])
async def get_shipments(
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список отгрузок.
    
    Требуется роль manager или admin.
    """
    shipment_repo = ShipmentRepository(db)
    offset = (page - 1) * page_size
    shipments, _ = await shipment_repo.get_all(limit=page_size, offset=offset)
    
    return [
        ShipmentResponse(
            shipment_id=s.shipment_id,
            order_id=s.order_id,
            employee_id=s.employee_id,
            carrier=s.carrier,
            tracking_number=s.tracking_number,
            status=s.status,
            shipped_date=s.shipped_date,
            estimated_delivery=s.estimated_delivery,
            actual_delivery=s.actual_delivery
        )
        for s in shipments
    ]


@router.post("/orders/{order_id}", response_model=ShipmentResponse, status_code=status.HTTP_201_CREATED)
async def create_shipment_for_order(
    order_id: int,
    shipment_data: ShipmentCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать отгрузку для заказа.
    
    Требуется роль manager или admin.
    
    - **carrier**: Транспортная компания
    - **tracking_number**: Трекер-номер (опционально)
    - **estimated_delivery**: Планируемая дата доставки (опционально)
    """
    shipment_service = ShipmentService(db)
    
    try:
        shipment = await shipment_service.create_shipment(
            order_id=order_id,
            carrier=shipment_data.carrier,
            tracking_number=shipment_data.tracking_number,
            estimated_delivery=shipment_data.estimated_delivery,
            employee_id=current_user.get("employee", {}).get("employee_id") if current_user.get("employee") else None
        )
        
        return ShipmentResponse(
            shipment_id=shipment.shipment_id,
            order_id=shipment.order_id,
            employee_id=shipment.employee_id,
            carrier=shipment.carrier,
            tracking_number=shipment.tracking_number,
            status=shipment.status,
            shipped_date=shipment.shipped_date,
            estimated_delivery=shipment.estimated_delivery,
            actual_delivery=shipment.actual_delivery
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{shipment_id}", response_model=ShipmentResponse)
async def get_shipment(
    shipment_id: int,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали отгрузки.
    
    Требуется роль manager или admin.
    """
    shipment_repo = ShipmentRepository(db)
    shipment = await shipment_repo.get_by_id(shipment_id)
    
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Отгрузка не найдена"
        )
    
    return ShipmentResponse(
        shipment_id=shipment.shipment_id,
        order_id=shipment.order_id,
        employee_id=shipment.employee_id,
        carrier=shipment.carrier,
        tracking_number=shipment.tracking_number,
        status=shipment.status,
        shipped_date=shipment.shipped_date,
        estimated_delivery=shipment.estimated_delivery,
        actual_delivery=shipment.actual_delivery
    )


@router.put("/{shipment_id}", response_model=ShipmentResponse)
async def update_shipment(
    shipment_id: int,
    shipment_data: ShipmentUpdate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить отгрузку.
    
    Требуется роль manager или admin.
    """
    shipment_service = ShipmentService(db)
    
    try:
        shipment = await shipment_service.update_shipment(
            shipment_id=shipment_id,
            carrier=shipment_data.carrier,
            tracking_number=shipment_data.tracking_number,
            estimated_delivery=shipment_data.estimated_delivery
        )
        
        return ShipmentResponse(
            shipment_id=shipment.shipment_id,
            order_id=shipment.order_id,
            employee_id=shipment.employee_id,
            carrier=shipment.carrier,
            tracking_number=shipment.tracking_number,
            status=shipment.status,
            shipped_date=shipment.shipped_date,
            estimated_delivery=shipment.estimated_delivery,
            actual_delivery=shipment.actual_delivery
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/{shipment_id}/status", response_model=ShipmentResponse)
async def update_shipment_status(
    shipment_id: int,
    status_data: ShipmentUpdateStatus,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить статус отгрузки.
    
    Требуется роль manager или admin.
    
    Статусы: pending, shipped, in_transit, delivered, returned
    """
    shipment_service = ShipmentService(db)
    
    try:
        shipment = await shipment_service.update_shipment_status(
            shipment_id=shipment_id,
            status=status_data.status
        )
        
        return ShipmentResponse(
            shipment_id=shipment.shipment_id,
            order_id=shipment.order_id,
            employee_id=shipment.employee_id,
            carrier=shipment.carrier,
            tracking_number=shipment.tracking_number,
            status=shipment.status,
            shipped_date=shipment.shipped_date,
            estimated_delivery=shipment.estimated_delivery,
            actual_delivery=shipment.actual_delivery
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
