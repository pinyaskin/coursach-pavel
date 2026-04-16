"""
Router для управления платежами.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.payment import (
    PaymentCreate,
    PaymentUpdateStatus,
    PaymentResponse
)
from app.repositories.payment_repo import PaymentRepository
from app.services.payment_service import PaymentService
from app.dependencies.auth import require_manager, require_customer, get_current_user_optional, get_current_user

router = APIRouter(prefix="/payments", tags=["Платежи"])


@router.get("", response_model=list[PaymentResponse])
async def get_payments(
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список платежей.
    
    Требуется роль manager или admin.
    """
    payment_repo = PaymentRepository(db)
    offset = (page - 1) * page_size
    payments, _ = await payment_repo.get_all(limit=page_size, offset=offset)
    
    return [
        PaymentResponse(
            payment_id=p.payment_id,
            order_id=p.order_id,
            payment_method=p.payment_method,
            payment_status=p.payment_status,
            payment_date=p.payment_date,
            amount=p.amount
        )
        for p in payments
    ]


@router.post("/orders/{order_id}", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment_for_order(
    order_id: int,
    payment_data: PaymentCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать платеж для заказа.
    
    Требуется роль customer (для своего заказа) или manager/admin.
    
    - **payment_method**: Способ оплаты (card, cash, online)
    - **amount**: Сумма платежа (опционально, берется из заказа)
    """
    payment_service = PaymentService(db)
    
    # Проверяем доступ к заказу
    if current_user.get("role") == "customer":
        # Проверяем что это заказ текущего пользователя
        from app.repositories.order_repo import OrderRepository
        order_repo = OrderRepository(db)
        order = await order_repo.get_by_id(order_id)
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Заказ не найден"
            )
        
        if order.customer_id != current_user.get("user").customer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Доступ запрещен"
            )
    
    try:
        payment = await payment_service.create_payment(
            order_id=order_id,
            payment_method=payment_data.payment_method,
            amount=float(payment_data.amount) if payment_data.amount else None
        )
        
        return PaymentResponse(
            payment_id=payment.payment_id,
            order_id=payment.order_id,
            payment_method=payment.payment_method,
            payment_status=payment.payment_status,
            payment_date=payment.payment_date,
            amount=payment.amount
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: int,
    current_user: dict = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали платежа.
    
    Требуется авторизация. Менеджеры видят все, покупатели только свои.
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    
    payment_repo = PaymentRepository(db)
    payment = await payment_repo.get_by_id(payment_id)
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Платеж не найден"
        )
    
    # Покупатели могут видеть только платежи за свои заказы
    if current_user.get("role") == "customer":
        from app.repositories.order_repo import OrderRepository
        order_repo = OrderRepository(db)
        order = await order_repo.get_by_id(payment.order_id)
        
        if order and order.customer_id != current_user.get("user").customer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Доступ запрещен"
            )
    
    return PaymentResponse(
        payment_id=payment.payment_id,
        order_id=payment.order_id,
        payment_method=payment.payment_method,
        payment_status=payment.payment_status,
        payment_date=payment.payment_date,
        amount=payment.amount
    )


@router.put("/{payment_id}/status", response_model=PaymentResponse)
async def update_payment_status(
    payment_id: int,
    status_data: PaymentUpdateStatus,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить статус платежа.
    
    Требуется роль manager или admin.
    
    Статусы: pending, success, failed, refunded
    """
    payment_service = PaymentService(db)
    
    valid_statuses = ["pending", "success", "failed", "refunded"]
    if status_data.payment_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неверный статус. Допустимые: {', '.join(valid_statuses)}"
        )
    
    try:
        if status_data.payment_status == "success":
            payment = await payment_service.confirm_payment(payment_id)
        elif status_data.payment_status == "refunded":
            payment = await payment_service.refund_payment(payment_id)
        else:
            payment_repo = PaymentRepository(db)
            payment = await payment_repo.get_by_id(payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Платеж не найден"
                )
            payment = await payment_repo.update_status(payment, status_data.payment_status)
        
        return PaymentResponse(
            payment_id=payment.payment_id,
            order_id=payment.order_id,
            payment_method=payment.payment_method,
            payment_status=payment.payment_status,
            payment_date=payment.payment_date,
            amount=payment.amount
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
