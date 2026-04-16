# Задачи разработки frontend ShopEasy

**На основе:** specs-frontend.md  
**Стек:** React 18 + Material UI v5 + TypeScript + Playwright (E2E)  
**Всего задач:** 24

---

## Этап 1: Настройка проекта и инфраструктура

### Задача 1: Инициализация проекта

**Цель:** Создать базовый проект Vite + React + TypeScript

**Шаги:**
```bash
npm create vite@latest shopeasy-frontend -- --template react-ts
cd shopeasy-frontend
npm install
```

**Установка зависимостей:**
```bash
# Core
npm install react-router-dom axios

# MUI
npm install @mui/material @mui/icons-material @emotion/react @emotion/styled

# State & Query
npm install @tanstack/react-query zustand

# Forms & Validation
npm install react-hook-form zod @hookform/resolvers

# Notifications & Charts
npm install notistack recharts

# Dev
npm install -D @types/node eslint prettier
```

**Структура папок:**
```
src/
├── app/
│   ├── providers/
│   ├── router/
│   └── store/
├── entities/
├── features/
├── shared/
│   ├── api/
│   ├── ui/
│   └── lib/
└── pages/
```

**Тесты:**
- [ ] `npm run dev` запускается без ошибок
- [ ] `npm run build` собирает проект
- [ ] ESLint проходит без ошибок

**E2E тест:**
```typescript
// tests/e2e/01-init.spec.ts
test('приложение загружается', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveTitle(/ShopEasy/);
});
```

---

### Задача 2: Настройка API-клиента и провайдеров

**Цель:** Настроить axios, React Query, Zustand

**Шаги:**
1. Создать `src/shared/api/client.ts` с интерцепторами
2. Создать `src/app/providers/QueryProvider.tsx`
3. Создать `src/app/providers/AuthProvider.tsx`
4. Создать `src/app/providers/NotificationProvider.tsx`

**Тесты:**
- [ ] API-клиент добавляет токен к запросам
- [ ] При 401 редирект на /auth/login
- [ ] QueryProvider оборачивает приложение

**E2E тест:**
```typescript
// tests/e2e/02-providers.spec.ts
test('API клиент добавляет Authorization header', async ({ page }) => {
  localStorage.setItem('access_token', 'test-token');
  await page.goto('/');
  // Проверка через network tab или моки
});
```

---

### Задача 3: Настройка роутинга и layout

**Цель:** Создать базовую структуру роутов и layout-компоненты

**Шаги:**
1. Создать `src/app/router/AppRouter.tsx`
2. Создать `src/widgets/Header.tsx`
3. Создать `src/widgets/Footer.tsx`
4. Создать `src/app/router/ProtectedRoute.tsx`

**Тесты:**
- [ ] Навигация между страницами работает
- [ ] Header отображается на всех страницах
- [ ] Footer отображается на всех страницах

**E2E тест:**
```typescript
// tests/e2e/03-routing.spec.ts
test('навигация работает', async ({ page }) => {
  await page.goto('/');
  await page.click('[data-testid="header-logo"]');
  await expect(page).toHaveURL('/');
  
  await page.click('[data-testid="header-login"]');
  await expect(page).toHaveURL('/auth/login');
});
```

---

## Этап 2: Аутентификация

### Задача 4: Страница входа

**Цель:** Реализовать форму логина

**Шаги:**
1. Создать `src/pages/auth/LoginPage.tsx`
2. Форма: email, password, кнопка "Войти"
3. Валидация Zod схемой
4. Сохранение токена в localStorage
5. Редирект на главную после входа

**Тесты:**
- [ ] Валидация email и password
- [ ] Успешный вход сохраняет токен
- [ ] Ошибка при неверных данных

**E2E тест:**
```typescript
// tests/e2e/04-login.spec.ts
test('успешный вход', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await expect(page).toHaveURL('/');
  await expect(page.locator('[data-testid="user-menu"]')).toBeVisible();
});

test('ошибка при неверном пароле', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'wrong');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="error-message"]')).toBeVisible();
});
```

---

### Задача 5: Страница регистрации

**Цель:** Реализовать форму регистрации покупателя

**Шаги:**
1. Создать `src/pages/auth/RegisterPage.tsx`
2. Форма: email, password, full_name, phone (опц.)
3. Валидация Zod
4. Создание пользователя и автоматический вход

**Тесты:**
- [ ] Валидация всех полей
- [ ] Регистрация создаёт пользователя
- [ ] Автоматический вход после регистрации

**E2E тест:**
```typescript
// tests/e2e/05-register.spec.ts
test('успешная регистрация', async ({ page }) => {
  const email = `test${Date.now()}@test.ru`;
  await page.goto('/auth/register');
  await page.fill('[name="email"]', email);
  await page.fill('[name="password"]', 'password123');
  await page.fill('[name="full_name"]', 'Тест Пользователь');
  await page.click('[type="submit"]');
  
  await expect(page).toHaveURL('/');
});
```

---

### Задача 6: Выход из системы

**Цель:** Реализовать logout

**Шаги:**
1. Добавить кнопку "Выход" в Header
2. Очистка localStorage
3. Редирект на главную

**Тесты:**
- [ ] Клик по "Выход" очищает токен
- [ ] Редирект на главную

**E2E тест:**
```typescript
// tests/e2e/06-logout.spec.ts
test('выход из системы', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.click('[data-testid="user-menu"]');
  await page.click('[data-testid="logout"]');
  
  await expect(page.locator('[data-testid="user-menu"]')).not.toBeVisible();
});
```

---

## Этап 3: Покупательская часть

### Задача 7: Главная страница

**Цель:** Витрина товаров и категорий

**Шаги:**
1. Создать `src/pages/shop/HomePage.tsx`
2. Hero-баннер
3. Сетка популярных товаров
4. Блок категорий

**Тесты:**
- [ ] Отображаются популярные товары
- [ ] Отображаются категории
- [ ] Клик по товару → карточка товара

**E2E тест:**
```typescript
// tests/e2e/07-home.spec.ts
test('главная страница отображает товары', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('[data-testid="product-card"]')).toHaveCount({ gte: 1 });
  await expect(page.locator('[data-testid="category-item"]')).toHaveCount({ gte: 1 });
});
```

---

### Задача 8: Каталог товаров с фильтрами

**Цель:** Страница каталога с фильтрацией

**Шаги:**
1. Создать `src/pages/shop/CatalogPage.tsx`
2. FilterPanel (цена, категория, бренд)
3. SortDropdown
4. Пагинация
5. Поиск по товарам

**Тесты:**
- [ ] Фильтр по цене работает
- [ ] Фильтр по категории работает
- [ ] Сортировка по цене/рейтингу
- [ ] Пагинация переключает страницы

**E2E тест:**
```typescript
// tests/e2e/08-catalog.spec.ts
test('фильтрация товаров', async ({ page }) => {
  await page.goto('/catalog');
  await page.fill('[name="min_price"]', '100');
  await page.fill('[name="max_price"]', '1000');
  await page.click('[data-testid="apply-filters"]');
  
  await expect(page.locator('[data-testid="product-card"]')).toHaveCount({ gte: 1 });
});

test('поиск товаров', async ({ page }) => {
  await page.goto('/catalog');
  await page.fill('[name="search"]', 'телефон');
  await page.press('[name="search"]', 'Enter');
  
  await expect(page.locator('[data-testid="product-card"]')).toHaveCount({ gte: 1 });
});
```

---

### Задача 9: Карточка товара

**Цель:** Детальная страница товара

**Шаги:**
1. Создать `src/pages/shop/ProductPage.tsx`
2. Галерея изображений
3. Информация о товаре
4. Кнопка "В корзину"
5. Блок отзывов

**Тесты:**
- [ ] Отображаются все данные товара
- [ ] Кнопка "В корзину" добавляет в Zustand store
- [ ] Отображаются отзывы

**E2E тест:**
```typescript
// tests/e2e/09-product.spec.ts
test('карточка товара', async ({ page }) => {
  await page.goto('/product/1');
  
  await expect(page.locator('[data-testid="product-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-price"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-description"]')).toBeVisible();
  
  await page.click('[data-testid="add-to-cart"]');
  await expect(page.locator('[data-testid="cart-badge"]')).toHaveText('1');
});
```

---

### Задача 10: Корзина (Zustand)

**Цель:** Управление корзиной покупок

**Шаги:**
1. Создать `src/app/store/cart.store.ts`
2. `src/pages/shop/CartPage.tsx`
3. Изменение количества
4. Удаление товаров
5. Подсчёт суммы

**Тесты:**
- [ ] Добавление товара в корзину
- [ ] Изменение количества
- [ ] Удаление товара
- [ ] Подсчёт итоговой суммы

**E2E тест:**
```typescript
// tests/e2e/10-cart.spec.ts
test('управление корзиной', async ({ page }) => {
  await page.goto('/product/1');
  await page.click('[data-testid="add-to-cart"]');
  
  await page.goto('/cart');
  await expect(page.locator('[data-testid="cart-item"]')).toHaveCount(1);
  
  await page.click('[data-testid="quantity-increase"]');
  await expect(page.locator('[data-testid="item-quantity"]')).toHaveText('2');
  
  await page.click('[data-testid="remove-item"]');
  await expect(page.locator('[data-testid="cart-empty"]')).toBeVisible();
});
```

---

### Задача 11: Оформление заказа (Checkout)

**Цель:** Форма оформления заказа

**Шаги:**
1. Создать `src/pages/shop/CheckoutPage.tsx`
2. Выбор адреса доставки
3. Способ оплаты
4. Комментарий к заказу
5. Создание заказа через API

**Тесты:**
- [ ] Выбор адреса из списка
- [ ] Создание нового адреса
- [ ] Выбор способа оплаты
- [ ] Успешное создание заказа

**E2E тест:**
```typescript
// tests/e2e/11-checkout.spec.ts
test('оформление заказа', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.goto('/product/1');
  await page.click('[data-testid="add-to-cart"]');
  
  await page.goto('/checkout');
  await page.selectOption('[name="address_id"]', '1');
  await page.click('[name="payment_method"][value="card"]');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="order-success"]')).toBeVisible();
  await expect(page).toHaveURL(/\/orders\/\d+/);
});
```

---

### Задача 12: Мои заказы

**Цель:** Список заказов пользователя

**Шаги:**
1. Создать `src/pages/shop/OrdersPage.tsx`
2. `src/pages/shop/OrderDetailsPage.tsx`
3. Отображение статусов
4. Детали заказа

**Тесты:**
- [ ] Список заказов отображается
- [ ] Статусы заказов
- [ ] Переход к деталям заказа

**E2E тест:**
```typescript
// tests/e2e/12-orders.spec.ts
test('список заказов', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.goto('/orders');
  await expect(page.locator('[data-testid="order-item"]')).toHaveCount({ gte: 1 });
  
  await page.click('[data-testid="order-details-link"]');
  await expect(page.locator('[data-testid="order-status"]')).toBeVisible();
});
```

---

### Задача 13: Профиль пользователя

**Цель:** Личный кабинет покупателя

**Шаги:**
1. Создать `src/pages/shop/ProfilePage.tsx`
2. Редактирование данных
3. Смена пароля (опц.)

**Тесты:**
- [ ] Отображение данных профиля
- [ ] Редактирование имени
- [ ] Редактирование телефона

**E2E тест:**
```typescript
// tests/e2e/13-profile.spec.ts
test('редактирование профиля', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.goto('/profile');
  await page.fill('[name="full_name"]', 'Новое Имя');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

### Задача 14: Адреса доставки

**Цель:** CRUD адресов пользователя

**Шаги:**
1. Создать `src/pages/shop/AddressesPage.tsx`
2. Список адресов
3. Добавление нового
4. Редактирование/удаление

**Тесты:**
- [ ] Список адресов
- [ ] Добавление адреса
- [ ] Редактирование адреса
- [ ] Удаление адреса

**E2E тест:**
```typescript
// tests/e2e/14-addresses.spec.ts
test('управление адресами', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.goto('/addresses');
  
  await page.click('[data-testid="add-address"]');
  await page.fill('[name="city"]', 'Москва');
  await page.fill('[name="street"]', 'ул. Тестовая');
  await page.fill('[name="house"]', '1');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="address-item"]')).toHaveCount({ gte: 1 });
});
```

---

### Задача 15: Избранное

**Цель:** Список избранных товаров

**Шаги:**
1. Создать `src/app/store/favorites.store.ts`
2. `src/pages/shop/FavoritesPage.tsx`
3. Кнопка "В избранное" в карточке товара

**Тесты:**
- [ ] Добавление в избранное
- [ ] Удаление из избранного
- [ ] Страница избранного

**E2E тест:**
```typescript
// tests/e2e/15-favorites.spec.ts
test('избранное', async ({ page }) => {
  await page.goto('/product/1');
  await page.click('[data-testid="add-to-favorites"]');
  
  await page.goto('/favorites');
  await expect(page.locator('[data-testid="favorite-item"]')).toHaveCount({ gte: 1 });
});
```

---

### Задача 16: Отзывы о товарах

**Цель:** Просмотр и создание отзывов

**Шаги:**
1. Создать `src/pages/shop/ReviewsPage.tsx`
2. `src/features/shop/ui/ReviewForm.tsx`
3. Проверка права на отзыв (куплен ли товар)

**Тесты:**
- [ ] Список отзывов на товаре
- [ ] Создание отзыва (если куплен)
- [ ] Ошибка если не куплен

**E2E тест:**
```typescript
// tests/e2e/16-reviews.spec.ts
test('создание отзыва', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'customer@test.ru');
  await page.fill('[name="password"]', 'password123');
  await page.click('[type="submit"]');
  
  await page.goto('/product/1');
  await page.click('[data-testid="write-review"]');
  await page.click('[data-testid="rating-5"]');
  await page.fill('[name="review_text"]', 'Отличный товар!');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

## Этап 4: Административная панель

### Задача 17: Layout админки и дашборд

**Цель:** Базовая структура админки

**Шаги:**
1. Создать `src/pages/admin/DashboardPage.tsx`
2. Sidebar с навигацией
3. KPI карточки (заказы, выручка)
4. График продаж (Recharts)

**Тесты:**
- [ ] Sidebar отображается
- [ ] KPI карточки с данными
- [ ] График продаж

**E2E тест:**
```typescript
// tests/e2e/17-dashboard.spec.ts
test('дашборд админа', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin');
  await expect(page.locator('[data-testid="kpi-orders"]')).toBeVisible();
  await expect(page.locator('[data-testid="kpi-revenue"]')).toBeVisible();
  await expect(page.locator('[data-testid="sales-chart"]')).toBeVisible();
});
```

---

### Задача 18: Управление заказами (админка)

**Цель:** Таблица заказов и смена статусов

**Шаги:**
1. Создать `src/pages/admin/OrdersPage.tsx`
2. MUI DataGrid для таблицы
3. Фильтры по статусу
4. Изменение статуса заказа

**Тесты:**
- [ ] Таблица заказов
- [ ] Фильтры работают
- [ ] Смена статуса

**E2E тест:**
```typescript
// tests/e2e/18-admin-orders.spec.ts
test('управление заказами', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/orders');
  
  await page.click('[data-testid="order-status-select"]');
  await page.click('[data-testid="status-confirmed"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

### Задача 19: Управление товарами (админка)

**Цель:** CRUD товаров

**Шаги:**
1. Создать `src/pages/admin/ProductsPage.tsx`
2. `src/features/admin/ui/ProductForm.tsx`
3. Загрузка изображений
4. Таблица товаров

**Тесты:**
- [ ] Список товаров
- [ ] Создание товара
- [ ] Редактирование товара
- [ ] Удаление товара

**E2E тест:**
```typescript
// tests/e2e/19-admin-products.spec.ts
test('создание товара', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/products');
  await page.click('[data-testid="add-product"]');
  
  await page.fill('[name="sku"]', 'TEST-001');
  await page.fill('[name="name"]', 'Тестовый товар');
  await page.fill('[name="price"]', '999');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

### Задача 20: Категории и поставщики

**Цель:** CRUD категорий и поставщиков

**Шаги:**
1. Создать `src/pages/admin/CategoriesPage.tsx`
2. Дерево категорий
3. `src/pages/admin/SuppliersPage.tsx`

**Тесты:**
- [ ] Дерево категорий
- [ ] Создание категории
- [ ] CRUD поставщиков

**E2E тест:**
```typescript
// tests/e2e/20-categories-suppliers.spec.ts
test('управление категориями', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/categories');
  await page.click('[data-testid="add-category"]');
  await page.fill('[name="name"]', 'Тестовая категория');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="category-item"]')).toHaveCount({ gte: 1 });
});
```

---

### Задача 21: Склад и инвентарь

**Цель:** Управление остатками

**Шаги:**
1. Создать `src/pages/admin/InventoryPage.tsx`
2. Таблица остатков
3. Журнал операций
4. Приход/расход/коррекция

**Тесты:**
- [ ] Отображение остатков
- [ ] Установка остатков
- [ ] Журнал операций

**E2E тест:**
```typescript
// tests/e2e/21-inventory.spec.ts
test('управление складом', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/inventory');
  await page.click('[data-testid="adjust-inventory"]');
  await page.fill('[name="quantity"]', '100');
  await page.selectOption('[name="operation_type"]', 'income');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

### Задача 22: Платежи и отгрузки

**Цель:** Управление платежами и отгрузками

**Шаги:**
1. Создать `src/pages/admin/PaymentsPage.tsx`
2. Подтверждение/возврат платежа
3. `src/pages/admin/ShipmentsPage.tsx`
4. Создание отгрузки

**Тесты:**
- [ ] Список платежей
- [ ] Подтверждение платежа
- [ ] Создание отгрузки
- [ ] Обновление статуса отгрузки

**E2E тест:**
```typescript
// tests/e2e/22-payments-shipments.spec.ts
test('подтверждение платежа', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/payments');
  await page.click('[data-testid="confirm-payment"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

### Задача 23: Модерация отзывов и сотрудники

**Цель:** Модерация отзывов и CRUD сотрудников

**Шаги:**
1. Создать `src/pages/admin/ReviewsPage.tsx`
2. Одобрение/отклонение отзывов
3. `src/pages/admin/EmployeesPage.tsx` (только admin)

**Тесты:**
- [ ] Список отзывов
- [ ] Модерация отзывов
- [ ] CRUD сотрудников

**E2E тест:**
```typescript
// tests/e2e/23-reviews-employees.spec.ts
test('модерация отзыва', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/reviews');
  await page.click('[data-testid="approve-review"]');
  
  await expect(page.locator('[data-testid="success-message"]')).toBeVisible();
});
```

---

## Этап 5: Финальная интеграция

### Задача 24: E2E тестирование полного цикла

**Цель:** Полные сценарии использования

**Сценарий 1: Покупка товара:**
```typescript
// tests/e2e/24-scenario-purchase.spec.ts
test('полный цикл покупки', async ({ page }) => {
  // Регистрация
  await page.goto('/auth/register');
  await page.fill('[name="email"]', `buyer${Date.now()}@test.ru`);
  await page.fill('[name="password"]', 'password123');
  await page.fill('[name="full_name"]', 'Покупатель');
  await page.click('[type="submit"]');
  
  // Выбор товара
  await page.goto('/catalog');
  await page.click('[data-testid="product-card"]:first-child');
  await page.click('[data-testid="add-to-cart"]');
  
  // Оформление
  await page.goto('/checkout');
  await page.click('[data-testid="add-address"]');
  await page.fill('[name="city"]', 'Москва');
  await page.fill('[name="street"]', 'ул. Пушкина');
  await page.fill('[name="house"]', '1');
  await page.click('[type="submit"]');
  
  await page.selectOption('[name="address_id"]', '1');
  await page.click('[name="payment_method"][value="card"]');
  await page.click('[type="submit"]');
  
  await expect(page.locator('[data-testid="order-success"]')).toBeVisible();
});
```

**Сценарий 2: Обработка заказа админом:**
```typescript
// tests/e2e/24-scenario-admin-order.spec.ts
test('обработка заказа админом', async ({ page }) => {
  await page.goto('/auth/login');
  await page.fill('[name="email"]', 'admin@shopeasy.ru');
  await page.fill('[name="password"]', 'admin123');
  await page.click('[type="submit"]');
  
  await page.goto('/admin/orders');
  
  // Подтверждение
  await page.click('[data-testid="order-status-select"]:first');
  await page.click('[data-testid="status-confirmed"]');
  
  // Оплата
  await page.goto('/admin/payments');
  await page.click('[data-testid="confirm-payment"]');
  
  // Отгрузка
  await page.goto('/admin/shipments');
  await page.click('[data-testid="create-shipment"]');
  await page.fill('[name="carrier"]', 'СДЭК');
  await page.fill('[name="tracking_number"]', 'TRACK123');
  await page.click('[type="submit"]');
});
```

---

## Сводная таблица задач

| № | Задача | Этап | E2E тесты | Ручные тесты |
|---|--------|------|-----------|--------------|
| 1 | Инициализация проекта | 1 | ✅ | ✅ |
| 2 | API-клиент и провайдеры | 1 | ✅ | ✅ |
| 3 | Роутинг и layout | 1 | ✅ | ✅ |
| 4 | Страница входа | 2 | ✅ | ✅ |
| 5 | Страница регистрации | 2 | ✅ | ✅ |
| 6 | Выход из системы | 2 | ✅ | ✅ |
| 7 | Главная страница | 3 | ✅ | ✅ |
| 8 | Каталог с фильтрами | 3 | ✅ | ✅ |
| 9 | Карточка товара | 3 | ✅ | ✅ |
| 10 | Корзина | 3 | ✅ | ✅ |
| 11 | Оформление заказа | 3 | ✅ | ✅ |
| 12 | Мои заказы | 3 | ✅ | ✅ |
| 13 | Профиль пользователя | 3 | ✅ | ✅ |
| 14 | Адреса доставки | 3 | ✅ | ✅ |
| 15 | Избранное | 3 | ✅ | ✅ |
| 16 | Отзывы о товарах | 3 | ✅ | ✅ |
| 17 | Дашборд админки | 4 | ✅ | ✅ |
| 18 | Управление заказами | 4 | ✅ | ✅ |
| 19 | Управление товарами | 4 | ✅ | ✅ |
| 20 | Категории и поставщики | 4 | ✅ | ✅ |
| 21 | Склад и инвентарь | 4 | ✅ | ✅ |
| 22 | Платежи и отгрузки | 4 | ✅ | ✅ |
| 23 | Отзывы и сотрудники | 4 | ✅ | ✅ |
| 24 | E2E сценарии | 5 | ✅ | ✅ |

---

## Запуск тестов

```bash
# Установка Playwright
npm install -D @playwright/test
npx playwright install

# Запуск всех E2E тестов
npx playwright test

# Запуск конкретного теста
npx playwright test tests/e2e/04-login.spec.ts

# Запуск с UI
npx playwright test --ui

# Запуск в headed режиме (видеть браузер)
npx playwright test --headed
```

---

## Ручные тесты (скрипты)

Для каждой задачи создаются скрипты в `manual-tests-frontend/`:

```bash
manual-tests-frontend/
├── 01-init.sh
├── 02-providers.sh
├── 03-routing.sh
├── 04-login.sh
├── 05-register.sh
├── ...
└── 24-scenarios.sh
```

Пример скрипта:
```bash
#!/bin/bash
# manual-tests-frontend/04-login.sh

echo "=== Тест входа ==="
echo "1. Откройте http://localhost:5173/auth/login"
echo "2. Введите email: customer@test.ru"
echo "3. Введите пароль: password123"
echo "4. Нажмите 'Войти'"
echo "5. Проверьте редирект на главную"
echo "6. Проверьте отображение меню пользователя"
```

---

## Конфигурация Playwright

```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 30000,
  use: {
    baseURL: 'http://localhost:5173',
    headless: true,
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
  ],
});
```

---

**Документ утверждён:** 16 апреля 2026 г.  
**Статус:** Готов к реализации

