"""
Router для управления избранным (wishlist).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.wishlist import WishlistResponse, WishlistItemResponse
from app.repositories.wishlist_repo import WishlistRepository
from app.repositories.product_repo import ProductRepository
from app.dependencies.auth import get_current_user, require_customer

router = APIRouter(prefix="/wishlist", tags=["Избранное"])


@router.get("", response_model=WishlistResponse)
async def get_wishlist(
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список избранного покупателя.

    Требуется авторизация как customer.
    """
    customer_id = current_user.get("customer_id")
    if not customer_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Customer ID not found")

    repo = WishlistRepository(db)
    items, total = await repo.get_all(customer_id)

    return WishlistResponse(
        items=[
            WishlistItemResponse(
                id=item.id,
                product_id=item.product_id,
                product_name=item.product.name,
                product_price=float(item.product.price),
                product_image_url=None,
                created_at=item.created_at
            )
            for item in items
        ],
        total=total
    )


@router.post("/items/{product_id}", response_model=WishlistItemResponse, status_code=status.HTTP_201_CREATED)
async def add_to_wishlist(
    product_id: int,
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Добавить товар в избранное.

    Требуется авторизация как customer.
    """
    customer_id = current_user.get("customer_id")
    if not customer_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Customer ID not found")

    # Проверяем существование товара
    product_repo = ProductRepository(db)
    product = await product_repo.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    repo = WishlistRepository(db)
    item = await repo.add(customer_id, product_id)

    return WishlistItemResponse(
        id=item.id,
        product_id=item.product_id,
        product_name=item.product.name,
        product_price=float(item.product.price),
        product_image_url=None,
        created_at=item.created_at
    )


@router.delete("/items/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_wishlist(
    product_id: int,
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить товар из избранного.

    Требуется авторизация как customer.
    """
    customer_id = current_user.get("customer_id")
    if not customer_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Customer ID not found")

    repo = WishlistRepository(db)
    removed = await repo.remove(customer_id, product_id)

    if not removed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found in wishlist")


@router.get("/check/{product_id}")
async def check_wishlist_item(
    product_id: int,
    current_user: dict = Depends(require_customer),
    db: AsyncSession = Depends(get_db)
):
    """
    Проверить, есть ли товар в избранном.

    Требуется авторизация как customer.
    """
    customer_id = current_user.get("customer_id")
    if not customer_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Customer ID not found")

    repo = WishlistRepository(db)
    is_in_wishlist = await repo.is_in_wishlist(customer_id, product_id)

    return {"product_id": product_id, "is_in_wishlist": is_in_wishlist}
