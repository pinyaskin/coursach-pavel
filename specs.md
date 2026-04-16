# Спецификация требований к бэкенд-системе ShopEasy

## 1. Общие сведения

### 1.1. Назначение документа
Данный документ описывает требования к бэкенд-части интернет-магазина ShopEasy, включая архитектуру, API, бизнес-логику и технические требования.

### 1.2. Область применения
Система предназначена для:
- Управления товарным каталогом
- Оформления и обработки заказов
- Учёта складских запасов
- Обработки платежей
- Управления доставкой
- Работы с отзывами и рейтингами

### 1.3. Роли пользователей
| Роль | Описание |
|------|----------|
| **Гость** | Неавторизованный пользователь, может просматривать каталог |
| **Покупатель (Customer)** | Авторизованный пользователь из БД `customers`, может оформлять заказы |
| **Сотрудник (Employee)** | Пользователь из конфига, имеет роль (manager/admin), доступ к админке |

> **Важно:** Для упрощения MVP аутентификация сотрудников реализована через конфигурационный файл. Данные сотрудников (email, пароль, роль) хранятся в `config.yaml`. При входе система ищет профиль в таблице `employees` по email. Покупатели аутентифицируются через таблицу `customers` в БД.

---

## 2. Технологический стек

| Компонент | Технология |
|-----------|------------|
| Язык программирования | Python 3.11+ |
| Веб-фреймворк | FastAPI 0.100+ |
| База данных | PostgreSQL 15+ |
| ORM | SQLAlchemy 2.0 + AsyncPG |
| Аутентификация | JWT (JSON Web Token) |
| Миграции БД | Alembic |
| Тестирование | Pytest + HTTPX |
| Документация | OpenAPI/Swagger (автогенерация FastAPI) |

---

## 3. Архитектура системы

### 3.1. Структура проекта
```
shopeasy-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Точка входа, создание приложения
│   ├── config.py               # Конфигурация (settings)
│   ├── database.py             # Подключение к БД, сессии
│   ├── models/                 # SQLAlchemy модели
│   │   ├── __init__.py
│   │   ├── customer.py
│   │   ├── address.py
│   │   ├── employee.py
│   │   ├── supplier.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── inventory.py
│   │   ├── order.py
│   │   ├── payment.py
│   │   ├── shipment.py
│   │   └── review.py
│   ├── schemas/                # Pydantic схемы (DTO)
│   │   ├── __init__.py
│   │   ├── customer.py
│   │   ├── address.py
│   │   ├── employee.py
│   │   ├── supplier.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── inventory.py
│   │   ├── order.py
│   │   ├── payment.py
│   │   ├── shipment.py
│   │   └── review.py
│   ├── routers/                # API эндпоинты
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── customers.py
│   │   ├── addresses.py
│   │   ├── employees.py
│   │   ├── suppliers.py
│   │   ├── categories.py
│   │   ├── products.py
│   │   ├── inventory.py
│   │   ├── orders.py
│   │   ├── payments.py
│   │   ├── shipments.py
│   │   └── reviews.py
│   ├── services/               # Бизнес-логика
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── customer.py
│   │   ├── order.py
│   │   ├── product.py
│   │   ├── inventory.py
│   │   ├── payment.py
│   │   └── shipment.py
│   ├── repositories/           # Доступ к данным
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── ...
│   ├── dependencies/           # Зависимости FastAPI
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── pagination.py
│   └── utils/                  # Утилиты
│       ├── __init__.py
│       ├── security.py         # Хеширование паролей, JWT
│       └── exceptions.py       # Кастомные исключения
├── tests/                      # Тесты
├── alembic/                    # Миграции БД
├── config.yaml                 # Конфигурация приложения
├── requirements.txt            # Зависимости
└── README.md
```

### 3.2. Принципы архитектуры
- **RESTful API** — соответствие принципам REST
- **Layered Architecture** — разделение на слои (routers → services → repositories)
- **Dependency Injection** — внедрение зависимостей через FastAPI Depends
- **Async/Await** — асинхронная работа с БД
- **Single Responsibility** — каждый модуль отвечает за одну сущность

---

## 4. API Спецификация

### 4.1. Базовые соглашения

| Параметр | Значение |
|----------|----------|
| Base URL | `/api/v1` |
| Content-Type | `application/json` |
| Формат дат | ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) |
| Пагинация | `?page=1&size=20` (page-based) |
| Сортировка | `?sort=field1,-field2` |

### 4.2. Коды ответов HTTP
| Код | Описание |
|-----|----------|
| 200 | Успешный запрос |
| 201 | Ресурс создан |
| 204 | Успешно, без содержимого |
| 400 | Ошибка валидации |
| 401 | Неавторизован |
| 403 | Доступ запрещён |
| 404 | Ресурс не найден |
| 409 | Конфликт (дублирование) |
| 422 | Ошибка валидации данных (Unprocessable Entity) |
| 500 | Внутренняя ошибка сервера |

### 4.3. Формат ответа API
```json
{
  "success": true,
  "data": { ... },
  "message": "Опциональное сообщение"
}
```

Для списков:
```json
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "size": 20,
    "total": 150,
    "pages": 8
  }
}
```

---

## 5. Endpoints API

### 5.1. Аутентификация и авторизация (`/auth`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| POST | `/auth/register` | Регистрация покупателя | Публичный |
| POST | `/auth/login` | Вход (покупатель или сотрудник) | Публичный |
| POST | `/auth/refresh` | Обновление токена | Авторизован |
| POST | `/auth/logout` | Выход | Авторизован |

**Логика аутентификации:**
1. Система получает email и пароль
2. Проверяет в конфиге: если email есть в `employees_auth` → аутентификация сотрудника
3. Если не найден в конфиге → проверка в БД `customers` → аутентификация покупателя
4. JWT-токен содержит claim с ролью (`customer`, `manager`, `admin`)

**Request/Response примеры:**

`POST /auth/register` (только покупатели)
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "Иван Петров",
  "phone": "+79991234567"
}
```

`POST /auth/login` (универсальный)
```json
{
  "email": "manager@shopeasy.ru",
  "password": "AdminPass123!"
}
```
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "role": "manager"
}
```

---

### 5.2. Покупатели (`/customers`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/customers/me` | Профиль текущего пользователя | Customer+ |
| PUT | `/customers/me` | Обновление профиля | Customer+ |
| GET | `/customers/me/orders` | Мои заказы | Customer |

---

### 5.3. Адреса (`/addresses`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/addresses` | Список адресов пользователя | Customer+ |
| POST | `/addresses` | Добавить адрес | Customer+ |
| GET | `/addresses/{id}` | Детали адреса | Customer+ |
| PUT | `/addresses/{id}` | Обновить адрес | Customer+ |
| DELETE | `/addresses/{id}` | Удалить адрес | Customer+ |

**Request пример:**
```json
{
  "country": "Россия",
  "city": "Москва",
  "street": "ул. Пушкина",
  "house": "10",
  "apartment": "25",
  "postal_code": "101000",
  "address_type": "delivery"
}
```

---

### 5.4. Категории (`/categories`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/categories` | Список категорий | Публичный |
| POST | `/categories` | Создать категорию | Manager+ |
| GET | `/categories/{id}` | Детали категории | Публичный |
| PUT | `/categories/{id}` | Обновить категорию | Manager+ |
| DELETE | `/categories/{id}` | Удалить категорию | Admin |
| GET | `/categories/{id}/products` | Товары категории | Публичный |

---

### 5.5. Товары (`/products`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/products` | Список товаров (с фильтрами) | Публичный |
| POST | `/products` | Создать товар | Manager+ |
| GET | `/products/{id}` | Детали товара | Публичный |
| PUT | `/products/{id}` | Обновить товар | Manager+ |
| DELETE | `/products/{id}` | Удалить товар | Admin |
| GET | `/products/{id}/reviews` | Отзывы о товаре | Публичный |
| GET | `/products/{id}/inventory` | Остатки товара | Manager+ |

**Query параметры для GET /products:**
- `category_id` — фильтр по категории
- `brand` — фильтр по бренду
- `min_price`, `max_price` — диапазон цен
- `search` — поиск по названию/описанию
- `in_stock` — только в наличии
- `sort` — сортировка (price, -price, name, rating)

**Request пример:**
```json
{
  "sku": "PROD-001",
  "name": "Смартфон XYZ",
  "description": "Описание товара",
  "price": 29990.00,
  "weight": 0.250,
  "brand": "BrandX",
  "is_active": true,
  "supplier_id": 1,
  "category_id": 5
}
```

---

### 5.6. Поставщики (`/suppliers`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/suppliers` | Список поставщиков | Manager+ |
| POST | `/suppliers` | Создать поставщика | Manager+ |
| GET | `/suppliers/{id}` | Детали поставщика | Manager+ |
| PUT | `/suppliers/{id}` | Обновить поставщика | Manager+ |
| DELETE | `/suppliers/{id}` | Удалить поставщика | Admin |

**Request пример:**
```json
{
  "name": "ООО Поставщик",
  "contact_info": "contact@supplier.ru; +79990000000"
}
```

---

### 5.7. Склад и инвентарь (`/inventory`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/inventory` | Все остатки | Manager+ |
| GET | `/inventory/{product_id}` | Остаток товара | Manager+ |
| PUT | `/inventory/{product_id}` | Обновить остаток | Manager+ |
| POST | `/inventory/logs` | Добавить запись в журнал | Manager+ |
| GET | `/inventory/logs` | История движений | Manager+ |

**Request пример (изменение остатка):**
```json
{
  "change_type": "income",
  "quantity_change": 100,
  "reference": "Приходная накладная №123",
  "responsible_employee_id": 5
}
```

---

### 5.8. Заказы (`/orders`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/orders` | Список заказов | Customer+ |
| POST | `/orders` | Создать заказ | Customer |
| GET | `/orders/{id}` | Детали заказа | Customer+ |
| PUT | `/orders/{id}/status` | Обновить статус | Manager+ |
| GET | `/orders/{id}/items` | Позиции заказа | Customer+ |
| POST | `/orders/{id}/items` | Добавить позицию | Manager+ |
| DELETE | `/orders/{id}/items/{item_id}` | Удалить позицию | Manager+ |

**Request пример (создание заказа):**
```json
{
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 5, "quantity": 1}
  ],
  "notes": "Доставить после 18:00"
}
```

**Статусы заказа:**
- `pending` — ожидает подтверждения
- `confirmed` — подтверждён
- `paid` — оплачен
- `shipped` — отправлен
- `delivered` — доставлен
- `cancelled` — отменён

---

### 5.9. Платежи (`/payments`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/payments` | Список платежей | Manager+ |
| POST | `/orders/{id}/payment` | Создать платёж для заказа | Customer+ |
| GET | `/payments/{id}` | Детали платежа | Customer+ |
| PUT | `/payments/{id}/status` | Обновить статус | Manager+ |

**Request пример:**
```json
{
  "payment_method": "card",
  "amount": 59980.00
}
```

**Статусы платежа:**
- `pending` — ожидает оплаты
- `success` — успешно
- `failed` — ошибка
- `refunded` — возвращён

---

### 5.10. Отгрузки (`/shipments`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/shipments` | Список отгрузок | Manager+ |
| POST | `/orders/{id}/shipment` | Создать отгрузку | Manager+ |
| GET | `/shipments/{id}` | Детали отгрузки | Customer+ |
| PUT | `/shipments/{id}` | Обновить отгрузку | Manager+ |
| PUT | `/shipments/{id}/status` | Обновить статус | Manager+ |

**Request пример:**
```json
{
  "employee_id": 3,
  "carrier": "СДЭК",
  "tracking_number": "1234567890",
  "estimated_delivery": "2024-05-20T18:00:00"
}
```

**Статусы отгрузки:**
- `pending` — ожидает отправки
- `shipped` — отправлено
- `in_transit` — в пути
- `delivered` — доставлено
- `returned` — возвращено

---

### 5.11. Отзывы (`/reviews`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/reviews` | Список отзывов (с фильтрами) | Публичный |
| POST | `/products/{id}/review` | Добавить отзыв | Customer |
| GET | `/reviews/{id}` | Детали отзыва | Публичный |
| PUT | `/reviews/{id}` | Обновить отзыв | Автор/Manager |
| DELETE | `/reviews/{id}` | Удалить отзыв | Автор/Manager/Admin |

**Request пример:**
```json
{
  "rating": 5,
  "review_text": "Отличный товар, рекомендую!"
}
```

---

### 5.12. Сотрудники (`/employees`)

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| GET | `/employees` | Список сотрудников | Admin |
| POST | `/employees` | Создать сотрудника | Admin |
| GET | `/employees/{id}` | Детали сотрудника | Admin |
| PUT | `/employees/{id}` | Обновить сотрудника | Admin |
| DELETE | `/employees/{id}` | Удалить сотрудника | Admin |

**Request пример:**
```json
{
  "full_name": "Менеджеров Менеджер",
  "role": "manager",
  "email": "manager@shopeasy.ru",
  "phone": "+79991112233",
  "department": "Продажи",
  "hire_date": "2024-01-15"
}
```

---

## 6. Модель данных

### 6.1. Схема БД
См. `schema.sql` — полная SQL-схема PostgreSQL.

### 6.2. Основные сущности

| Сущность | Таблица | Описание |
|----------|---------|----------|
| Customer | `customers` | Покупатели |
| Address | `addresses` | Адреса доставки/оплаты |
| Employee | `employees` | Сотрудники |
| Supplier | `suppliers` | Поставщики |
| Category | `categories` | Категории товаров (иерархические) |
| Product | `products` | Товары |
| Inventory | `inventory` | Складские остатки |
| InventoryLog | `inventory_logs` | Журнал движений |
| Order | `orders` | Заказы |
| OrderItem | `order_items` | Позиции заказа |
| Payment | `payments` | Платежи |
| Shipment | `shipments` | Отгрузки |
| Review | `reviews` | Отзывы |

---

## 7. Безопасность

### 7.1. Аутентификация
- JWT-токены (access + refresh)
- Access token: 1 час
- Refresh token: 7 дней
- Хранение токенов: HTTP-only cookies или Authorization header
- **Двухуровневая аутентификация:**
  - Сотрудники: проверка по `employees_auth` в конфиге → поиск профиля в БД по email
  - Покупатели: проверка по таблице `customers` в БД

### 7.2. Авторизация
- Ролевая модель (RBAC)
- Роли хранятся в БД (`employees.role`)
- Декораторы/зависимости для проверки прав
- Владельцы ресурсов могут редактировать только свои данные
- JWT-токен содержит claim с ролью пользователя

### 7.3. Безопасность паролей
- Хеширование: bcrypt (cost=12)
- Минимальная длина: 8 символов
- Требования: буквы + цифры + спецсимволы

### 7.4. Защита API
- Rate limiting (опционально через Redis)
- CORS для разрешённых доменов
- Input валидация через Pydantic
- SQL injection защита (ORM parameterized queries)

---

## 8. Бизнес-логика

### 8.1. Оформление заказа
1. Проверка наличия товаров
2. Резервирование товаров (уменьшение inventory)
3. Создание заказа со статусом `pending`
4. Создание позиций заказа
5. Расчёт общей суммы

### 8.2. Обработка платежа
1. Создание платежа со статусом `pending`
2. После подтверждения → статус `success`
3. Обновление статуса заказа на `paid`

### 8.3. Отгрузка заказа
1. Создание отгрузки после оплаты
2. Назначение ответственного сотрудника
3. Обновление статуса при изменении

### 8.4. Управление остатками
1. При создании заказа → уменьшение остатка
2. При возврате/отмене → увеличение остатка
3. Все изменения логируются в `inventory_logs`

### 8.5. Отзывы
1. Только купившие товар могут оставлять отзывы
2. Один отзыв на товар от покупателя
3. Возможность редактирования своего отзыва

---

## 10. Обработка ошибок

### 10.1. Формат ошибки
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Ошибка валидации данных",
    "details": [
      {"field": "email", "message": "Некорректный email"}
    ]
  }
}
```

### 10.2. Типы ошибок
- `VALIDATION_ERROR` — ошибка валидации
- `NOT_FOUND` — ресурс не найден
- `UNAUTHORIZED` — неавторизован
- `FORBIDDEN` — доступ запрещён
- `CONFLICT` — конфликт данных
- `INTERNAL_ERROR` — внутренняя ошибка

---

## 11. Логирование и мониторинг

### 11.1. Логирование
- Уровень: INFO (prod), DEBUG (dev)
- Формат: JSON
- Содержимое: timestamp, level, message, context

### 11.2. Аудит
- Логирование критических операций (создание заказа, платеж)
- Сохранение пользователя и времени операции

---

## 12. Тестирование

### 12.1. Типы тестов
- **Unit-тесты** — сервисы, утилиты
- **Integration-тесты** — API endpoints с тестовой БД
- **E2E-тесты** — полные сценарии использования

### 12.2. Покрытие
- Минимальное покрытие: 80%
- Критические пути: 100%

---

## 13. Конфигурация и развёртывание

### 13.1. Конфигурационный файл
Все настройки приложения хранятся в файле `config.yaml` в корне проекта. **Переменные окружения не используются** — все чувствительные данные (пароли, ключи, connection string) записываются непосредственно в конфиг.

**Структура config.yaml:**
```yaml
# config.yaml

# Общие настройки приложения
app:
  name: "ShopEasy"
  env: "development"  # development / production
  debug: true
  host: "0.0.0.0"
  port: 8000
  api_prefix: "/api/v1"

# База данных
database:
  url: "postgresql+asyncpg://user:password@localhost:5432/shopeasy"
  pool_size: 10
  pool_pre_ping: true

# JWT настройки
jwt:
  secret_key: "your-super-secret-key-change-in-production"
  algorithm: "HS256"
  access_token_expire_minutes: 60
  refresh_token_expire_days: 7

# Сотрудники для аутентификации
# Хранятся здесь для упрощения MVP (не в БД)
# При входе система ищет профиль в employees по email
employees_auth:
  - email: "admin@shopeasy.ru"
    password_hash: "$2b$12$..."  # bcrypt хэш
    role: "admin"
  - email: "manager@shopeasy.ru"
    password_hash: "$2b$12$..."  # bcrypt хэш
    role: "manager"

# Логирование
logging:
  level: "INFO"  # DEBUG / INFO / WARNING / ERROR
  format: "json"  # json / text
  output: "stdout"  # stdout / file
  file_path: "logs/app.log"

# CORS настройки для фронтенда
cors:
  allow_origins:
    - "http://localhost:3000"
    - "http://localhost:8080"
  allow_credentials: true
  allow_methods:
    - "*"
  allow_headers:
    - "*"
```

### 13.2. Загрузка конфигурации
Конфигурация загружается при старте приложения через Pydantic Settings:

```python
# app/config.py
from pydantic import BaseModel
import yaml

class AppConfig(BaseModel):
    # ... модель конфигурации
    pass

def load_config() -> AppConfig:
    with open("config.yaml", "r") as f:
        config_data = yaml.safe_load(f)
    return AppConfig(**config_data)
```

### 13.3. Безопасность конфигурации
- Файл `config.yaml` должен быть исключён из системы контроля версий (`.gitignore`)
- Для production используется отдельный файл `config.prod.yaml`
- Права доступа к файлу: `chmod 600 config.yaml` (только чтение владельцем)

---

## 14. MVP Scope (Минимальная версия)

### 14.1. Входит в MVP
- ✅ Регистрация/авторизация покупателей
- ✅ Каталог товаров (просмотр, фильтры, поиск)
- ✅ Корзина и оформление заказа
- ✅ Управление профилем и адресами
- ✅ Просмотр статусов заказа
- ✅ Отзывы о товарах
- ✅ Базовое управление товарами (админка)

### 14.2. Отложено (Post-MVP)
- ❌ Программа лояльности
- ❌ Мультивалютность
- ❌ CRM-функционал
- ❌ Интеграция с маркетплейсами
- ❌ Сложная аналитика и отчёты

---

## 16. Приложения

### 16.1. Ссылки
- [Схема БД](./schema.sql)
- [Конфигурация](./config.yaml)
- [Требования (lab.md)](./lab.md)

### 16.2. Контакты
Документация поддерживается командой разработки ShopEasy.
