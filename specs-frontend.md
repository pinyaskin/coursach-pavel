# Спецификация frontend-приложения ShopEasy

**Версия:** 1.0  
**Дата:** 16 апреля 2026 г.  
**Стек:** React 18 + Material UI v5 + TypeScript

---

## 1. Общее описание

### 1.1 Назначение

Frontend-приложение для интернет-магазина ShopEasy с двумя основными разделами:
- **/shop** — покупательская часть (каталог, заказы, профиль)
- **/admin** — административная панель (управление магазином)

### 1.2 Роли пользователей

| Роль | Описание | Доступ |
|------|----------|--------|
| **Покупатель** | Физические лица, покупающие товары | /shop + личный кабинет |
| **Менеджер** | Сотрудники магазина | /admin (ограниченный доступ) |
| **Администратор** | Полные права управления | /admin (полный доступ) |

---

## 2. Архитектура приложения

### 2.1 Структура проекта

```
shopeasy-frontend/
├── public/
├── src/
│   ├── app/                    # Конфигурация приложения
│   │   ├── providers/          # AuthProvider, QueryProvider, ThemeProvider
│   │   ├── router/             # AppRouter, shop.routes, admin.routes
│   │   └── store/              # Zustand: cart.store, ui.store, favorites.store
│   │
│   ├── entities/               # Сущности (типы, модели)
│   │   ├── user/, product/, order/, category/, review/
│   │
│   ├── features/               # Бизнес-логика по фичам
│   │   ├── auth/, shop/, orders/, admin/, profile/
│   │
│   ├── widgets/                # Композитные компоненты
│   │   ├── Header/, Footer/, Sidebar/, ProductGrid/
│   │
│   ├── shared/                 # Общие компоненты
│   │   ├── ui/, lib/, hooks/, api/
│   │
│   └── pages/                  # Страницы
│       ├── shop/, admin/, auth/
│
├── .env, .eslintrc, tsconfig.json, vite.config.ts
└── package.json
```

### 2.2 Управление состоянием

| Инструмент | Назначение |
|------------|------------|
| **TanStack Query** | Данные с сервера (товары, заказы, пользователи), кэширование, фоновое обновление |
| **Zustand** | Локальное состояние (корзина, избранное, UI-состояние) |

### 2.3 API-клиент

```typescript
// src/shared/api/client.ts
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/auth/login';
    }
    return Promise.reject(error);
  }
);

export { api };
```

---

## 3. Маршрутизация

### 3.1 Карта маршрутов

**Публичные:**
- `/auth/login` — Вход
- `/auth/register` — Регистрация
- `/` — Главная
- `/catalog` — Каталог
- `/product/:id` — Карточка товара

**Покупатель (customer):**
- `/cart` — Корзина
- `/checkout` — Оформление заказа
- `/orders` — Мои заказы
- `/orders/:id` — Детали заказа
- `/profile` — Профиль
- `/addresses` — Адреса
- `/reviews` — Мои отзывы
- `/favorites` — Избранное

**Админка (manager/admin):**
- `/admin` — Дашборд
- `/admin/orders` — Заказы
- `/admin/products` — Товары
- `/admin/categories` — Категории
- `/admin/suppliers` — Поставщики
- `/admin/inventory` — Склад
- `/admin/payments` — Платежи
- `/admin/shipments` — Отгрузки
- `/admin/reviews` — Модерация отзывов
- `/admin/employees` — Сотрудники (только admin)
- `/admin/customers` — Покупатели

### 3.2 Защита маршрутов

```typescript
// src/app/router/ProtectedRoute.tsx
interface ProtectedRouteProps {
  children: ReactNode;
  roles?: ('customer' | 'manager' | 'admin')[];
  redirectTo?: string;
}

const ProtectedRoute = ({ children, roles, redirectTo = '/auth/login' }) => {
  const { user, isLoading } = useAuth();
  if (isLoading) return <LoadingSpinner />;
  if (!user) return <Navigate to={redirectTo} replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/unauthorized" replace />;
  return <>{children}</>;
};
```

---

## 4. Страницы и компоненты

### 4.1 Покупательская часть

| Страница | Компоненты | Описание |
|----------|------------|----------|
| **Главная** | HeroBanner, ProductGrid, Categories | Витрина, акции, категории |
| **Каталог** | FilterPanel, ProductGrid, Pagination, SortDropdown | Фильтры, сортировка, поиск |
| **Товар** | ProductGallery, ProductInfo, Reviews, AddToCart | Карточка, отзывы, покупка |
| **Корзина** | CartList, CartSummary | Товары, количество, сумма |
| **Checkout** | AddressSelect, PaymentMethod, OrderConfirm | Оформление заказа |
| **Заказы** | OrderList, OrderStatus | История заказов |
| **Профиль** | ProfileForm, AddressesList | Личные данные, адреса |
| **Избранное** | FavoritesList | Избранные товары |

### 4.2 Административная часть

| Раздел | Компоненты | Описание |
|--------|------------|----------|
| **Дашборд** | KPICards, SalesChart, RecentOrders | Статистика, графики |
| **Заказы** | OrdersTable (DataGrid), OrderDetails, StatusChange | Управление заказами |
| **Товары** | ProductsTable, ProductForm | CRUD товаров |
| **Категории** | CategoryTree, CategoryForm | Дерево категорий |
| **Склад** | InventoryTable, InventoryLogs | Остатки, журнал |
| **Платежи** | PaymentsTable, PaymentActions | Подтверждение, возврат |
| **Отгрузки** | ShipmentsTable, ShipmentForm | Трекинг, статусы |
| **Отзывы** | ReviewsList, ModerationActions | Одобрение/удаление |
| **Сотрудники** | EmployeesTable, EmployeeForm | CRUD (только admin) |

---

## 5. Типы данных (TypeScript)

### 5.1 Пользователь и аутентификация

```typescript
// src/entities/user/types.ts
export type UserRole = 'customer' | 'manager' | 'admin';
export type UserType = 'customer' | 'employee';

export interface User {
  email: string;
  role: UserRole;
  userType: UserType;
  customerId?: number;
  employeeId?: number;
}

export interface Customer {
  customer_id: number;
  email: string;
  full_name: string;
  phone?: string;
}

export interface Employee {
  employee_id: number;
  full_name: string;
  email: string;
  role: UserRole;
  department?: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  role: UserRole;
  user_type: UserType;
}
```

### 5.2 Товары

```typescript
// src/entities/product/types.ts
export interface Category {
  category_id: number;
  name: string;
  description?: string;
  parent_id?: number;
  children?: Category[];
}

export interface Product {
  product_id: number;
  sku: string;
  name: string;
  description?: string;
  price: number;
  category_id?: number;
  supplier_id?: number;
  brand?: string;
  is_active: boolean;
  images?: ProductImage[];
  rating?: number;
  reviews_count?: number;
}

export interface Inventory {
  product_id: number;
  quantity: number;
  reserved: number;
  available: number;
}

export interface InventoryLog {
  log_id: number;
  product_id: number;
  operation_type: 'income' | 'expense' | 'adjustment';
  quantity: number;
  balance_after: number;
  comment?: string;
  created_at: string;
}
```

### 5.3 Заказы и платежи

```typescript
// src/entities/order/types.ts
export type OrderStatus = 'pending' | 'confirmed' | 'paid' | 'shipped' | 'delivered' | 'cancelled';
export type PaymentStatus = 'pending' | 'success' | 'failed' | 'refunded';
export type ShipmentStatus = 'pending' | 'shipped' | 'in_transit' | 'delivered' | 'returned';

export interface Order {
  order_id: number;
  customer_id: number;
  order_date: string;
  order_status: OrderStatus;
  total_amount: number;
  items: OrderItem[];
}

export interface OrderItem {
  product_id: number;
  quantity: number;
  price_per_unit: number;
  product?: Product;
}

export interface Payment {
  payment_id: number;
  order_id: number;
  payment_method: 'card' | 'cash' | 'online';
  payment_status: PaymentStatus;
  amount: number;
}

export interface Shipment {
  shipment_id: number;
  order_id: number;
  carrier: string;
  tracking_number?: string;
  status: ShipmentStatus;
  estimated_delivery?: string;
  actual_delivery?: string;
}
```

### 5.4 Отзывы

```typescript
// src/entities/review/types.ts
export interface Review {
  review_id: number;
  product_id: number;
  customer_id: number;
  customer_name?: string;
  rating: number; // 1-5
  review_text?: string;
  review_date: string;
}
```

---

## 6. API-методы

### 6.1 Аутентификация

```typescript
// src/features/auth/api/auth.api.ts
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  logout: () => api.post('/auth/logout'),
  getCurrentUser: () => api.get('/auth/me'),
};
```

### 6.2 Товары

```typescript
// src/features/shop/api/products.api.ts
export const productsApi = {
  getList: (params) => api.get('/products', { params }),
  getById: (id) => api.get(`/products/${id}`),
  create: (data) => api.post('/products', data),
  update: (id, data) => api.put(`/products/${id}`, data),
  delete: (id) => api.delete(`/products/${id}`),
};
```

### 6.3 Заказы

```typescript
// src/features/orders/api/orders.api.ts
export const ordersApi = {
  getList: (params) => api.get('/orders', { params }),
  getById: (id) => api.get(`/orders/${id}`),
  create: (data) => api.post('/orders', data),
  updateStatus: (id, status) => api.put(`/orders/${id}/status`, { order_status: status }),
};
```

### 6.4 Остальные API

```typescript
// Аналогично для:
// - categoriesApi, suppliersApi, inventoryApi
// - paymentsApi, shipmentsApi, reviewsApi
// - employeesApi, customersApi, addressesApi
```

---

## 7. Зависимости

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "@mui/material": "^5.15.0",
    "@mui/icons-material": "^5.15.0",
    "@mui/x-data-grid": "^6.18.0",
    "@tanstack/react-query": "^5.12.0",
    "zustand": "^4.4.0",
    "axios": "^1.6.0",
    "recharts": "^2.10.0",
    "react-hook-form": "^7.48.0",
    "zod": "^3.22.0",
    "@hookform/resolvers": "^3.3.0",
    "notistack": "^3.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0",
    "eslint": "^8.55.0",
    "@typescript-eslint/parser": "^6.13.0",
    "prettier": "^3.1.0"
  }
}
```

---

## 8. UI-кит (Material UI)

### 8.1 Тема

```typescript
// src/app/providers/ThemeProvider.tsx
import { createTheme } from '@mui/material/styles';

export const theme = createTheme({
  palette: {
    mode: 'light',
    primary: { main: '#1976d2' },
    secondary: { main: '#9c27b0' },
    success: { main: '#4caf50' },
    error: { main: '#f44336' },
  },
  shape: { borderRadius: 8 },
  components: {
    MuiButton: { styleOverrides: { root: { textTransform: 'none', borderRadius: 8 } } },
    MuiCard: { styleOverrides: { root: { borderRadius: 12 } } },
  },
});
```

### 8.2 Основные компоненты

| Компонент | Использование |
|-----------|---------------|
| `AppBar` | Шапка сайта |
| `Drawer` | Боковое меню админки |
| `Card` | Карточка товара |
| `DataGrid` | Таблицы в админке |
| `TextField` | Поля ввода |
| `Button` | Кнопки |
| `Chip` | Статусы |
| `Snackbar` | Уведомления |
| `Dialog` | Модальные окна |
| `Rating` | Звёзды отзыва |

---

## 9. Уведомления и валидация

### 9.1 Уведомления (notistack)

```typescript
// src/app/providers/NotificationProvider.tsx
<SnackbarProvider maxSnack={3} anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}>
  {children}
</SnackbarProvider>

// Использование:
enqueueSnackbar('Товар добавлен в корзину', { type: 'success' });
enqueueSnackbar('Ошибка при оплате', { type: 'error' });
```

### 9.2 Валидация (Zod + React Hook Form)

```typescript
// src/features/auth/lib/validators.ts
import { z } from 'zod';

export const loginSchema = z.object({
  email: z.string().email('Некорректный email'),
  password: z.string().min(6, 'Минимум 6 символов'),
});

export const productSchema = z.object({
  sku: z.string().min(1, 'Обязательное поле'),
  name: z.string().min(1, 'Обязательное поле'),
  price: z.number().positive('Цена должна быть больше 0'),
});
```

---

## 10. План разработки

| Этап | Задачи | Длительность |
|------|--------|--------------|
| **1. Настройка** | Инициализация, зависимости, конфиги | 2-3 дня |
| **2. Базовая структура** | Роутинг, провайдеры, API-клиент, layout | 3-4 дня |
| **3. Аутентификация** | Вход, регистрация, ProtectedRoute | 2-3 дня |
| **4. Покупательская часть** | Главная, каталог, товар, корзина, заказы, профиль | 7-10 дней |
| **5. Админ-панель** | Дашборд, заказы, товары, склад, платежи, отгрузки, отзывы, сотрудники | 10-14 дней |
| **6. Тестирование** | Интеграция, багфикс, оптимизация | 3-5 дней |

**Итого:** 27-39 рабочих дней (~6-8 недель)

---

## 11. Требования к производительности

| Метрика | Целевое значение |
|---------|------------------|
| First Contentful Paint | < 1.5 с |
| Time to Interactive | < 3.5 с |
| Lighthouse Performance | > 90 |
| Размер бандла (gzip) | < 500 КБ |

### Оптимизации

- Code splitting по роутам
- Lazy loading изображений
- Кэширование API через React Query
- Мемоизация (React.memo, useMemo)
- Виртуализация списков (DataGrid)

---

## 12. Безопасность

### 12.1 Хранение токенов

```typescript
// Для MVP:
localStorage.setItem('access_token', token);
localStorage.setItem('user_role', role);

// Для продакшена: httpOnly cookies
```

### 12.2 Защита

- Проверка роли на каждый защищённый роут
- Logout при 401 ошибке
- Санитизация пользовательского ввода
- Escape выводимых данных

---

## 13. Развёртывание

### 13.1 Сборка

```bash
npm run build
# Output: dist/
```

### 13.2 Docker

```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

### 13.3 Переменные окружения

```bash
# .env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=ShopEasy
```

---

## 14. Карта экранов

```
┌─────────────────────────────────────────────────────────────┐
│                     ShopEasy Frontend                       │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐           ┌─────────────────┐         │
│  │   Публичные     │           │   Авторизация   │         │
│  │  • Главная      │           │  • Вход         │         │
│  │  • Каталог      │◄─────────►│  • Регистрация  │         │
│  │  • Товар        │           │                 │         │
│  └─────────────────┘           └─────────────────┘         │
│                                                             │
│  ┌─────────────────┐           ┌─────────────────┐         │
│  │   Покупатель    │           │    Админка      │         │
│  │  • Корзина      │           │  • Дашборд      │         │
│  │  • Заказ        │           │  • Заказы       │         │
│  │  • Мои заказы   │           │  • Товары       │         │
│  │  • Профиль      │           │  • Склад        │         │
│  │  • Избранное    │           │  • Платежи      │         │
│  │                 │           │  • Отгрузки     │         │
│  │                 │           │  • Отзывы       │         │
│  │                 │           │  • Сотрудники   │         │
│  └─────────────────┘           └─────────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

---

## 15. Глоссарий

| Термин | Определение |
|--------|-------------|
| **SKU** | Stock Keeping Unit — артикул товара |
| **MVP** | Minimum Viable Product — минимально жизнеспособный продукт |
| **CRUD** | Create, Read, Update, Delete — базовые операции |
| **E2E** | End-to-End — сквозное тестирование |
| **TanStack Query** | Библиотека для управления серверным состоянием |
| **Zustand** | Легковесный менеджер состояния для React |

---

**Документ утверждён:** 16 апреля 2026 г.  
**Статус:** Готов к реализации
