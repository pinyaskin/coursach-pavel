"""
Router для управления отзывами.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.review import ReviewCreate, ReviewUpdate, ReviewResponse
from app.repositories.review_repo import ReviewRepository
from app.repositories.order_repo import OrderRepository
from app.dependencies.auth import require_customer, get_current_user_optional, get_current_user

router = APIRouter(prefix="/reviews", tags=["Отзывы"])


@router.get("", response_model=list[ReviewResponse])
async def get_reviews(
    product_id: Optional[int] = Query(None, description="ID товара для фильтрации"),
    min_rating: Optional[int] = Query(None, ge=1, le=5, description="Минимальный рейтинг"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список отзывов с фильтрами.
    
    Публичный endpoint (не требует авторизации).
    
    - **product_id**: ID товара (опционально)
    - **min_rating**: Минимальный рейтинг (опционально)
    """
    review_repo = ReviewRepository(db)
    offset = (page - 1) * page_size
    reviews, _ = await review_repo.get_all(
        product_id=product_id,
        min_rating=min_rating,
        limit=page_size,
        offset=offset
    )
    
    return [
        ReviewResponse(
            review_id=r.review_id,
            product_id=r.product_id,
            customer_id=r.customer_id,
            customer_name=r.customer.full_name if r.customer else None,
            rating=r.rating,
            review_text=r.review_text,
            review_date=r.review_date
        )
        for r in reviews
    ]


@router.post("/products/{product_id}", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review_for_product(
    product_id: int,
    review_data: ReviewCreate,
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Добавить отзыв о товаре.
    
    Требуется роль customer.
    
    - **rating**: Рейтинг (1-5)
    - **review_text**: Текст отзыва (опционально)
    """
    customer_id = current_user.get("customer_id")
    
    review_repo = ReviewRepository(db)
    
    # Проверяем что отзыв еще не создан
    if await review_repo.exists_for_product_by_customer(product_id, customer_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже оставляли отзыв на этот товар"
        )
    
    # Проверяем что покупатель купил этот товар
    order_repo = OrderRepository(db)
    has_purchased = await order_repo.customer_has_purchased_product(customer_id, product_id)
    
    if not has_purchased:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только покупавшие товар могут оставлять отзывы"
        )
    
    from app.models.review import Review
    review = Review(
        product_id=product_id,
        customer_id=customer_id,
        rating=review_data.rating,
        review_text=review_data.review_text
    )
    
    created_review = await review_repo.create(review)
    
    customer = current_user.get("customer")
    return ReviewResponse(
        review_id=created_review.review_id,
        product_id=created_review.product_id,
        customer_id=created_review.customer_id,
        customer_name=customer.full_name if customer else None,
        rating=created_review.rating,
        review_text=created_review.review_text,
        review_date=created_review.review_date
    )


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(
    review_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить детали отзыва.
    
    Публичный endpoint (не требует авторизации).
    """
    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_id(review_id)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Отзыв не найден"
        )
    
    return ReviewResponse(
        review_id=review.review_id,
        product_id=review.product_id,
        customer_id=review.customer_id,
        customer_name=review.customer.full_name if review.customer else None,
        rating=review.rating,
        review_text=review.review_text,
        review_date=review.review_date
    )


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить отзыв.
    
    Требуется авторизация. Автор отзыва или менеджер могут обновлять.
    """
    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_id(review_id)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Отзыв не найден"
        )
    
    # Проверяем права доступа
    user_role = current_user.get("role")
    user_type = current_user.get("user_type")
    user = current_user.get("user")
    
    # Получаем customer_id
    customer_id = None
    if user_type == "customer" and user:
        customer_id = user.customer_id
    
    # Только автор или менеджер может обновлять
    if user_role not in ["manager", "admin"] and review.customer_id != customer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен"
        )
    
    update_data = {}
    if review_data.rating is not None:
        update_data["rating"] = review_data.rating
    if review_data.review_text is not None:
        update_data["review_text"] = review_data.review_text
    
    updated_review = await review_repo.update(review, **update_data)
    
    return ReviewResponse(
        review_id=updated_review.review_id,
        product_id=updated_review.product_id,
        customer_id=updated_review.customer_id,
        customer_name=updated_review.customer.full_name if updated_review.customer else None,
        rating=updated_review.rating,
        review_text=updated_review.review_text,
        review_date=updated_review.review_date
    )


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(
    review_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить отзыв.
    
    Требуется авторизация. Автор отзыва или менеджер могут удалять.
    """
    review_repo = ReviewRepository(db)
    review = await review_repo.get_by_id(review_id)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Отзыв не найден"
        )
    
    # Проверяем права доступа
    user_role = current_user.get("role")
    user_type = current_user.get("user_type")
    user = current_user.get("user")
    
    # Получаем customer_id
    customer_id = None
    if user_type == "customer" and user:
        customer_id = user.customer_id
    
    # Только автор или менеджер может удалять
    if user_role not in ["manager", "admin"] and review.customer_id != customer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен"
        )
    
    await review_repo.delete(review)
