"""
Router для управления товарами.
"""

from typing import Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse
)
from app.repositories.product_repo import ProductRepository
from app.dependencies.auth import require_manager, require_admin

router = APIRouter(prefix="/products", tags=["Товары"])


@router.get("", response_model=ProductListResponse)
async def get_products(
    category_id: Optional[int] = Query(None, description="ID категории"),
    brand: Optional[str] = Query(None, description="Бренд"),
    min_price: Optional[Decimal] = Query(None, description="Минимальная цена"),
    max_price: Optional[Decimal] = Query(None, description="Максимальная цена"),
    search: Optional[str] = Query(None, description="Поиск по названию и описанию"),
    sort: Optional[str] = Query(None, description="Сортировка: price_asc, price_desc, name_asc, name_desc"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    page_size: int = Query(20, ge=1, le=100, description="Размер страницы"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получить список товаров с фильтрами.
    
    Публичный endpoint (доступен без авторизации).
    
    **Параметры:**
    - **category_id**: Фильтр по категории
    - **brand**: Фильтр по бренду
    - **min_price**: Минимальная цена
    - **max_price**: Максимальная цена
    - **search**: Поиск по названию и описанию
    - **sort**: Сортировка (price_asc, price_desc, name_asc, name_desc)
    - **page**: Номер страницы
    - **page_size**: Размер страницы (1-100)
    """
    repo = ProductRepository(db)
    products, total = await repo.get_all(
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        search=search,
        sort=sort,
        page=page,
        page_size=page_size
    )
    
    return ProductListResponse(
        items=[
            ProductResponse(
                product_id=p.product_id,
                sku=p.sku,
                name=p.name,
                description=p.description,
                price=p.price,
                weight=p.weight,
                brand=p.brand,
                is_active=p.is_active,
                supplier_id=p.supplier_id,
                category_id=p.category_id,
                category_name=p.category.name if p.category else None
            )
            for p in products
        ],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать товар.
    
    Требуется роль manager или admin.
    
    - **sku**: Артикул товара (уникальный)
    - **name**: Название товара
    - **description**: Описание (опционально)
    - **price**: Цена
    - **weight**: Вес (опционально)
    - **brand**: Бренд (опционально)
    - **is_active**: Активен ли товар
    - **supplier_id**: ID поставщика (опционально)
    - **category_id**: ID категории (опционально)
    """
    repo = ProductRepository(db)
    
    # Проверяем уникальность SKU
    if await repo.sku_exists(product_data.sku):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Товар с таким SKU уже существует"
        )
    
    product = Product(
        sku=product_data.sku,
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        weight=product_data.weight,
        brand=product_data.brand,
        is_active=product_data.is_active,
        supplier_id=product_data.supplier_id,
        category_id=product_data.category_id
    )
    
    created = await repo.create(product)
    
    return ProductResponse(
        product_id=created.product_id,
        sku=created.sku,
        name=created.name,
        description=created.description,
        price=created.price,
        weight=created.weight,
        brand=created.brand,
        is_active=created.is_active,
        supplier_id=created.supplier_id,
        category_id=created.category_id
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить товар по ID.
    
    Публичный endpoint (доступен без авторизации).
    """
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    return ProductResponse(
        product_id=product.product_id,
        sku=product.sku,
        name=product.name,
        description=product.description,
        price=product.price,
        weight=product.weight,
        brand=product.brand,
        is_active=product.is_active,
        supplier_id=product.supplier_id,
        category_id=product.category_id
    )


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить товар.
    
    Требуется роль manager или admin.
    """
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    # Проверяем уникальность SKU если он меняется
    if product_data.sku is not None and product_data.sku != product.sku:
        if await repo.sku_exists(product_data.sku, exclude_id=product_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Товар с таким SKU уже существует"
            )
    
    # Обновляем только указанные поля
    update_data = product_data.model_dump(exclude_unset=True)
    updated = await repo.update(product, **update_data)
    
    return ProductResponse(
        product_id=updated.product_id,
        sku=updated.sku,
        name=updated.name,
        description=updated.description,
        price=updated.price,
        weight=updated.weight,
        brand=updated.brand,
        is_active=updated.is_active,
        supplier_id=updated.supplier_id,
        category_id=updated.category_id
    )


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить товар.
    
    Требуется роль admin.
    """
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    await repo.delete(product)
    return None


@router.get("/{product_id}/reviews")
async def get_product_reviews(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить отзывы о товаре.
    
    Публичный endpoint (доступен без авторизации).
    """
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден"
        )
    
    # Заглушка - отзывы будут реализованы в Задаче 14
    return {"product_id": product_id, "reviews": [], "message": "Отзывы будут доступны позже"}


# Импортируем Product здесь чтобы избежать циклического импорта
from app.models.product import Product  # noqa: E402
