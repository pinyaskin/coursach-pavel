"""
Router для управления заказами.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.order import (
    OrderCreate,
    OrderUpdateStatus,
    OrderResponse,
    OrderListResponse,
    OrderItemResponse,
    OrderItemCreate
)
from app.models.order_item import OrderItem
from app.repositories.order_repo import OrderRepository
from app.repositories.product_repo import ProductRepository
from app.services.order_service import OrderService
from app.dependencies.auth import require_customer, require_manager, get_current_user_optional

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.get("", response_model=OrderListResponse)
async def get_orders(
    customer_id: Optional[int] = Query(None, description="Фильтр по покупателю (только для менеджеров)"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    current_user: dict = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список заказов.
    
    - Покупатели видят только свои заказы
    - Менеджеры видят все заказы или могут фильтровать по покупателю
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    
    order_repo = OrderRepository(db)
    offset = (page - 1) * page_size
    
    # Покупатели видят только свои заказы
    if current_user.get("role") == "customer":
        customer_id = current_user.get("customer_id")
        orders, total = await order_repo.get_by_customer_id(
            customer_id=customer_id,
            limit=page_size,
            offset=offset
        )
    else:
        # Менеджеры видят все заказы
        if customer_id is not None:
            orders, total = await order_repo.get_by_customer_id(
                customer_id=customer_id,
                limit=page_size,
                offset=offset
            )
        else:
            orders, total = await order_repo.get_all(
                limit=page_size,
                offset=offset
            )
    
    return OrderListResponse(
        items=[
            OrderResponse(
                order_id=o.order_id,
                customer_id=o.customer_id,
                order_date=o.order_date,
                order_status=o.order_status,
                total_amount=o.total_amount,
                notes=o.notes
            )
            for o in orders
        ],
        total=total
    )


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать заказ.
    
    Требуется роль customer.
    
    - **items**: Список товаров в заказе
    - **notes**: Комментарий к заказу (опционально)
    """
    order_service = OrderService(db)
    
    try:
        order, items = await order_service.create_order(
            customer_id=current_user.get("customer_id"),
            items=[{"product_id": i.product_id, "quantity": i.quantity} for i in order_data.items],
            notes=order_data.notes
        )
        
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            order_date=order.order_date,
            order_status=order.order_status,
            total_amount=order.total_amount,
            notes=order.notes
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: dict = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали заказа.
    
    - Покупатели видят только свои заказы
    - Менеджеры видят все заказы
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    
    order_repo = OrderRepository(db)
    order = await order_repo.get_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Покупатели могут видеть только свои заказы
    if current_user.get("role") == "customer" and order.customer_id != current_user.get("customer_id"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен"
        )
    
    return OrderResponse(
        order_id=order.order_id,
        customer_id=order.customer_id,
        order_date=order.order_date,
        order_status=order.order_status,
        total_amount=order.total_amount,
        notes=order.notes
    )


@router.put("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    status_data: OrderUpdateStatus,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить статус заказа.
    
    Требуется роль manager или admin.
    
    Статусы: pending, confirmed, paid, shipped, delivered, cancelled
    """
    order_repo = OrderRepository(db)
    order = await order_repo.get_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Проверка допустимых статусов
    valid_statuses = ["pending", "confirmed", "paid", "shipped", "delivered", "cancelled"]
    if status_data.order_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неверный статус. Допустимые: {', '.join(valid_statuses)}"
        )
    
    updated_order = await order_repo.update_status(order, status_data.order_status)
    
    return OrderResponse(
        order_id=updated_order.order_id,
        customer_id=updated_order.customer_id,
        order_date=updated_order.order_date,
        order_status=updated_order.order_status,
        total_amount=updated_order.total_amount,
        notes=updated_order.notes
    )


@router.get("/{order_id}/items", response_model=list[OrderItemResponse])
async def get_order_items(
    order_id: int,
    current_user: dict = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить позиции заказа.
    
    - Покупатели видят только свои заказы
    - Менеджеры видят все заказы
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    
    order_repo = OrderRepository(db)
    order = await order_repo.get_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Покупатели могут видеть только свои заказы
    if current_user.get("role") == "customer" and order.customer_id != current_user.get("customer_id"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен"
        )
    
    items = await order_repo.get_items_by_order_id(order_id)
    
    return [
        OrderItemResponse(
            order_item_id=item.order_item_id,
            order_id=item.order_id,
            product_id=item.product_id,
            quantity=item.quantity,
            price_per_unit=item.price_per_unit
        )
        for item in items
    ]


@router.post("/{order_id}/items", response_model=OrderItemResponse, status_code=status.HTTP_201_CREATED)
async def add_order_item(
    order_id: int,
    item_data: OrderItemCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Добавить позицию в заказ.

    Требуется роль manager или admin.
    """
    order_repo = OrderRepository(db)
    order = await order_repo.get_by_id(order_id)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )

    # Нельзя добавлять позиции в завершенные заказы
    if order.order_status in ["delivered", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя изменить завершенный заказ"
        )

    # Получаем цену товара
    product_repo = ProductRepository(db)
    product = await product_repo.get_by_id(item_data.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )

    new_item = OrderItem(
        order_id=order_id,
        product_id=item_data.product_id,
        quantity=item_data.quantity,
        price_per_unit=product.price
    )

    created_item = await order_repo.add_item(new_item)

    # Пересчитываем сумму заказа
    order_service = OrderService(db)
    await order_service.calculate_order_total(order_id)

    return OrderItemResponse(
        order_item_id=created_item.order_item_id,
        order_id=created_item.order_id,
        product_id=created_item.product_id,
        quantity=created_item.quantity,
        price_per_unit=created_item.price_per_unit
    )


@router.delete("/{order_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order_item(
    order_id: int,
    item_id: int,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить позицию из заказа.
    
    Требуется роль manager или admin.
    """
    order_repo = OrderRepository(db)
    order = await order_repo.get_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    item = await order_repo.get_item_by_id(item_id)
    
    if not item or item.order_id != order_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Позиция не найдена"
        )
    
    # Нельзя удалять позиции из завершенных заказов
    if order.order_status in ["delivered", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя изменить завершенный заказ"
        )
    
    await order_repo.delete_item(item)
    
    # Пересчитываем сумму заказа
    order_service = OrderService(db)
    await order_service.calculate_order_total(order_id)
    
    return None
