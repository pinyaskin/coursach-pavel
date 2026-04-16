"""
Репозиторий для работы с товарами.
"""

from typing import List, Optional, Tuple
from decimal import Decimal

from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.product import Product


class ProductRepository:
    """Репозиторий для операций с товарами"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Получить товар по ID.

        Args:
            product_id: ID товара

        Returns:
            Product или None
        """
        result = await self.session.execute(
            select(Product)
            .options(selectinload(Product.supplier), selectinload(Product.category))
            .where(Product.product_id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        category_id: Optional[int] = None,
        brand: Optional[str] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        search: Optional[str] = None,
        sort: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Product], int]:
        """
        Получить список товаров с фильтрами и пагинацией.

        Args:
            category_id: Фильтр по категории
            brand: Фильтр по бренду
            min_price: Минимальная цена
            max_price: Максимальная цена
            search: Поиск по названию и описанию
            sort: Сортировка (price_asc, price_desc, name_asc, name_desc)
            page: Номер страницы
            page_size: Размер страницы

        Returns:
            Кортеж (список товаров, общее количество)
        """
        # Базовый запрос для подсчета
        count_query = select(func.count()).select_from(Product)
        
        # Базовый запрос для данных
        query = select(Product).options(
            selectinload(Product.supplier),
            selectinload(Product.category)
        )

        # Применяем фильтры
        filters = []

        if category_id is not None:
            filters.append(Product.category_id == category_id)

        if brand is not None:
            filters.append(Product.brand == brand)

        if min_price is not None:
            filters.append(Product.price >= min_price)

        if max_price is not None:
            filters.append(Product.price <= max_price)

        if search is not None and search.strip():
            search_pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    Product.name.ilike(search_pattern),
                    Product.description.ilike(search_pattern)
                )
            )

        # Применяем фильтры к запросам
        if filters:
            count_query = count_query.where(and_(*filters))
            query = query.where(and_(*filters))

        # Получаем общее количество
        count_result = await self.session.execute(count_query)
        total = count_result.scalar()

        # Применяем сортировку
        if sort == "price_asc":
            query = query.order_by(Product.price.asc())
        elif sort == "price_desc":
            query = query.order_by(Product.price.desc())
        elif sort == "name_asc":
            query = query.order_by(Product.name.asc())
        elif sort == "name_desc":
            query = query.order_by(Product.name.desc())
        else:
            # По умолчанию сортировка по ID
            query = query.order_by(Product.product_id.asc())

        # Применяем пагинацию
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = await self.session.execute(query)
        products = list(result.scalars().all())

        return products, total

    async def create(self, product: Product) -> Product:
        """
        Создать товар.

        Args:
            product: Объект товара

        Returns:
            Созданный товар
        """
        self.session.add(product)
        await self.session.commit()
        await self.session.refresh(product)
        return product

    async def update(self, product: Product, **kwargs) -> Product:
        """
        Обновить товар.

        Args:
            product: Объект товара для обновления
            **kwargs: Поля для обновления

        Returns:
            Обновленный товар
        """
        for field, value in kwargs.items():
            if value is not None and hasattr(product, field):
                setattr(product, field, value)

        await self.session.commit()
        await self.session.refresh(product)
        return product

    async def delete(self, product: Product) -> bool:
        """
        Удалить товар.

        Args:
            product: Объект товара

        Returns:
            True если удален
        """
        await self.session.delete(product)
        await self.session.commit()
        return True

    async def exists(self, product_id: int) -> bool:
        """
        Проверить существование товара.

        Args:
            product_id: ID товара

        Returns:
            True если существует
        """
        result = await self.session.execute(
            select(Product).where(Product.product_id == product_id)
        )
        return result.scalar_one_or_none() is not None

    async def sku_exists(self, sku: str, exclude_id: Optional[int] = None) -> bool:
        """
        Проверить существует ли SKU.

        Args:
            sku: SKU для проверки
            exclude_id: Исключить товар с этим ID (для обновления)

        Returns:
            True если SKU существует
        """
        query = select(Product).where(Product.sku == sku)
        if exclude_id is not None:
            query = query.where(Product.product_id != exclude_id)
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none() is not None
