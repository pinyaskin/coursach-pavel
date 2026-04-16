"""
Router для управления категориями товаров.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryWithChildrenResponse
from app.repositories.category_repo import CategoryRepository
from app.dependencies.auth import get_current_user, require_manager, require_admin

router = APIRouter(prefix="/categories", tags=["Категории"])


@router.get("", response_model=list[CategoryWithChildrenResponse])
async def get_categories(
    db: AsyncSession = Depends(get_db)
):
    """
    Получить все категории (публичный endpoint).
    
    Возвращает иерархическую структуру категорий.
    """
    repo = CategoryRepository(db)
    categories = await repo.get_all()
    return categories


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Создать категорию (требуется роль manager или admin).
    
    - **name**: Название категории
    - **description**: Описание (опционально)
    - **parent_category_id**: ID родительской категории (опционально)
    """
    repo = CategoryRepository(db)
    
    # Проверяем существование родительской категории если указана
    if category_data.parent_category_id:
        parent = await repo.get_by_id(category_data.parent_category_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Родительская категория не найдена"
            )
    
    category = Category(
        name=category_data.name,
        description=category_data.description,
        parent_category_id=category_data.parent_category_id
    )
    
    created = await repo.create(category)
    return CategoryResponse(
        category_id=created.category_id,
        name=created.name,
        description=created.description,
        parent_category_id=created.parent_category_id
    )


@router.get("/{category_id}", response_model=CategoryWithChildrenResponse)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить категорию по ID (публичный endpoint).
    
    Возвращает категорию с дочерними категориями.
    """
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: dict = Depends(require_manager),
    db: AsyncSession = Depends(get_db)
):
    """
    Обновить категорию (требуется роль manager или admin).
    
    - **name**: Название категории (опционально)
    - **description**: Описание (опционально)
    - **parent_category_id**: ID родительской категории (опционально)
    """
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    # Проверяем существование родительской категории если указана
    if category_data.parent_category_id:
        parent = await repo.get_by_id(category_data.parent_category_id)
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Родительская категория не найдена"
            )
        # Нельзя сделать категорию дочерней самой себе
        if parent.category_id == category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нельзя сделать категорию дочерней самой себе"
            )
    
    # Обновляем только указанные поля
    update_data = category_data.model_dump(exclude_unset=True)
    updated = await repo.update(category, **update_data)
    
    return CategoryResponse(
        category_id=updated.category_id,
        name=updated.name,
        description=updated.description,
        parent_category_id=updated.parent_category_id
    )


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    current_user: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Удалить категорию (требуется роль admin).
    
    Требуется роль admin для удаления категорий.
    """
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    # Проверяем есть ли дочерние категории
    children = await repo.get_by_parent(category_id)
    if children:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить категорию с дочерними категориями"
        )
    
    await repo.delete(category)
    return None


@router.get("/{category_id}/products", response_model=list)
async def get_category_products(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Получить товары категории (публичный endpoint).
    
    Возвращает список товаров в категории.
    """
    repo = CategoryRepository(db)
    category = await repo.get_by_id(category_id)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    
    # Возвращаем товары категории
    return [
        {
            "product_id": product.product_id,
            "name": product.name,
            "price": float(product.price) if product.price else None,
            "category_id": product.category_id
        }
        for product in category.products
    ]


# Импортируем Category здесь чтобы избежать циклического импорта
from app.models.category import Category  # noqa: E402
