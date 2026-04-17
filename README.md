# ShopEasy — База данных интернет-магазина

PostgreSQL база данных с ролевой моделью доступа (RBAC) для интернет-магазина.

## 🏗️ Архитектура

- **PostgreSQL 15** — основная БД с ролевой моделью и RLS
- **pgAdmin 4** — веб-интерфейс для администрирования
- **Alembic** — миграции базы данных

## 🚀 Быстрый старт

### Запуск сервисов

```bash
docker-compose up -d
```

### Остановка

```bash
docker-compose down
```

### Полная очистка (удаление всех данных)

```bash
docker-compose down -v
```

## 🌐 Доступ к сервисам

### pgAdmin

- **URL**: http://localhost:15050
- **Email**: admin@shopeasy.com
- **Пароль**: admin_password

Сервер PostgreSQL уже настроен в pgAdmin.

### PostgreSQL

```
Хост: localhost
Порт: 15432
База данных: shopdb
```

## 👥 Роли и права доступа

| Роль | Логин | Пароль | Права |
|------|-------|--------|-------|
| `shop_admin` | admin_password | Полный доступ ко всем таблицам, функциям и данным |
| `shop_manager` | manager_password | Чтение большинства данных, обновление inventory и shipments |
| `shop_customer` | customer_password | Только свои данные через RLS (Row Level Security) |

### Подключение через psql

**Администратор:**
```bash
psql -h localhost -p 15432 -U shop_admin -d shopdb
```

**Менеджер:**
```bash
psql -h localhost -p 15432 -U shop_manager -d shopdb
```

**Покупатель:**
```bash
psql -h localhost -p 15432 -U shop_customer -d shopdb
```

## 📋 Тестовые данные

При инициализации создаются:

**Покупатель:**
- ID: 1
- Email: customer@test.ru
- Пароль: password123

**Товары:**
| ID | Название | Цена | Остаток |
|----|----------|------|---------|
| 1 | Смартфон XYZ | 29999 | 50 шт |
| 2 | Футболка Basic | 999 | 200 шт |
| 3 | Книга по PostgreSQL | 1499 | 30 шт |

---

## 🔧 Использование функций базы данных

### Функции для покупателя

#### 🛒 Оформление заказа — `place_order()`

Создаёт новый заказ, резервирует товары на складе, создаёт платёж и отгрузку.

**Параметры:**
- `p_customer_id` — ID покупателя
- `p_items` — JSONB массив товаров: `[{"product_id": 1, "quantity": 2}]`
- `p_delivery_address_id` — ID адреса доставки (может быть NULL)
- `p_payment_method` — способ оплаты ('card', 'cash', etc.)
- `p_notes` — примечание к заказу (необязательно)

**Пример:**
```sql
-- Установить контекст покупателя
SELECT set_customer_context(1);

-- Оформить заказ
SELECT place_order(
    1,                                          -- ID покупателя
    '[{"product_id": 1, "quantity": 2}]'::jsonb, -- Товары
    NULL,                                       -- ID Адреса (NULL если не нужен)
    'card',                                     -- Способ оплаты
    'Доставить до 18:00'                        -- Примечание
);
```

**Возвращает:** ID созданного заказа

**Что делает:**
1. Проверяет существование покупателя
2. Создаёт заказ со статусом 'pending'
3. Для каждого товара:
   - Проверяет наличие на складе
   - Добавляет позицию в заказ
   - Уменьшает остаток на складе
   - Создаёт запись в журнале движения товаров
4. Обновляет общую сумму заказа
5. Создаёт платёж со статусом 'pending'
6. Создаёт отгрузку со статусом 'pending'

---

#### ❌ Отмена заказа — `cancel_order()`

Отменяет заказ и возвращает товары на склад.

**Параметры:**
- `p_order_id` — ID заказа
- `p_customer_id` — ID покупателя (для проверки прав)

**Пример:**
```sql
SELECT cancel_order(1, 1);  -- order_id, customer_id
```

**Что делает:**
1. Проверяет, что заказ принадлежит покупателю
2. Проверяет статус (можно отменить только 'pending' или 'confirmed')
3. Возвращает все товары на склад
4. Создаёт записи в журнале движения товаров
5. Меняет статусы заказа, платежа и отгрузки на 'cancelled'

---

#### ⭐ Добавление отзыва — `add_review()`

Добавляет отзыв о товаре.

**Параметры:**
- `p_customer_id` — ID покупателя
- `p_product_id` — ID товара
- `p_rating` — оценка (1-5)
- `p_review_text` — текст отзыва (необязательно)

**Пример:**
```sql
SELECT add_review(
    1,              -- ID покупателя
    1,              -- ID товара
    5,              -- Оценка (1-5)
    'Отличный товар!' -- Текст отзыва
);
```

**Возвращает:** ID созданного отзыва

**Важно:** Можно оставить отзыв только на товары, которые были куплены и получены (статус заказа 'completed').

---

### Функции для менеджера

#### ✅ Подтверждение заказа — `confirm_order()`

Подтверждает заказ для дальнейшей обработки.

**Параметры:**
- `p_order_id` — ID заказа
- `p_employee_id` — ID сотрудника

**Пример:**
```sql
SELECT confirm_order(1, 1);  -- order_id, employee_id
```

**Что делает:**
1. Проверяет статус заказа (должен быть 'pending')
2. Меняет статус на 'confirmed'
3. Создаёт запись в журнале о подтверждении

---

#### 💳 Обработка платежа — `process_payment()`

Отмечает платёж как совершённый.

**Параметры:**
- `p_order_id` — ID заказа
- `p_employee_id` — ID сотрудника

**Пример:**
```sql
SELECT process_payment(1, 1);  -- order_id, employee_id
```

**Что делает:**
1. Проверяет статус платежа (должен быть 'pending')
2. Устанавливает статус 'completed'
3. Устанавливает дату платежа
4. Если заказ был подтверждён — меняет статус на 'paid'

---

#### 📦 Отправка заказа — `ship_order()`

Создаёт отгрузку и меняет статус заказа.

**Параметры:**
- `p_order_id` — ID заказа
- `p_employee_id` — ID сотрудника
- `p_carrier` — служба доставки (например, 'CDEK', 'Почта России')
- `p_tracking_number` — трек-номер
- `p_estimated_delivery` — планируемая дата доставки

**Пример:**
```sql
SELECT ship_order(
    1,                              -- ID заказа
    1,                              -- ID сотрудника
    'CDEK',                         -- Служба доставки
    'TRACK123456789',               -- Трек-номер
    '2024-01-20 18:00:00'           -- Планируемая доставка
);
```

**Что делает:**
1. Проверяет статус заказа (должен быть 'confirmed' или 'paid')
2. Обновляет данные отгрузки
3. Устанавливает статус 'shipped'
4. Устанавливает дату отправки

---

#### 📭 Завершение доставки — `deliver_order()`

Отмечает заказ как доставленный.

**Параметры:**
- `p_order_id` — ID заказа
- `p_employee_id` — ID сотрудника

**Пример:**
```sql
SELECT deliver_order(1, 1);  -- order_id, employee_id
```

**Что делает:**
1. Проверяет статус отгрузки (должен быть 'shipped')
2. Устанавливает статус 'delivered'
3. Устанавливает фактическую дату доставки
4. Меняет статус заказа на 'completed'

---

#### 📦 Обновление остатков — `update_inventory()`

Изменяет количество товара на складе.

**Параметры:**
- `p_product_id` — ID товара
- `p_quantity_change` — изменение количества (+/-)
- `p_employee_id` — ID ответственного сотрудника
- `p_change_type` — тип операции (например, 'receipt', 'writeoff', 'adjustment')
- `p_reference` — комментарий/основание (необязательно)

**Примеры:**
```sql
-- Поступление товара
SELECT update_inventory(
    1,              -- ID товара
    100,            -- Количество (положительное = приход)
    1,              -- ID сотрудника
    'receipt',      -- Тип операции
    'Накладная №123' -- Основание
);

-- Списание товара
SELECT update_inventory(
    1,              -- ID товара
    -5,             -- Количество (отрицательное = расход)
    1,              -- ID сотрудника
    'writeoff',     -- Тип операции
    'Брак'          -- Основание
);
```

**Возвращает:** Новое количество товара на складе

---

### Функции для администратора

#### 👤 Создание покупателя — `create_customer_user()`

Создаёт нового покупателя и соответствующего пользователя БД.

**Параметры:**
- `p_full_name` — ФИО
- `p_email` — Email (уникальный)
- `p_password_hash` — Хэш пароля
- `p_phone` — Телефон (необязательно)

**Пример:**
```sql
SELECT create_customer_user(
    'Иванов Иван Иванович',    -- ФИО
    'ivan@example.com',        -- Email
    'secure_password_hash',    -- Хэш пароля
    '+79991234567'             -- Телефон
);
```

**Возвращает:** ID созданного покупателя

**Что делает:**
1. Создаёт запись в таблице customers
2. Создаёт пользователя БД с именем `customer_<id>`
3. Назначает роль `shop_customer`
4. Устанавливает контекст покупателя для сессии

---

#### 👨‍💼 Создание менеджера — `create_manager_user()`

Создаёт нового сотрудника-менеджера и пользователя БД.

**Параметры:**
- `p_full_name` — ФИО
- `p_email` — Email (уникальный)
- `p_phone` — Телефон (необязательно)
- `p_department` — Отдел (по умолчанию 'Sales')

**Пример:**
```sql
SELECT create_manager_user(
    'Петров Пётр Петрович',    -- ФИО
    'petr@shopeasy.com',       -- Email
    '+79997654321',            -- Телефон
    'Sales'                    -- Отдел
);
```

**Возвращает:** ID созданного сотрудника

**Что делает:**
1. Создаёт запись в таблице employees
2. Создаёт пользователя БД с именем `manager_<id>`
3. Назначает роль `shop_manager`

---

## 🔐 Row Level Security (RLS)

Для роли `shop_customer` включена защита на уровне строк:

| Таблица | Политика |
|---------|----------|
| `customers` | Видит только свою запись |
| `addresses` | Видит только свои адреса |
| `orders` | Видит только свои заказы |
| `order_items` | Видит только товары в своих заказах |
| `payments` | Видит только платежи своих заказов |
| `reviews` | Видит только свои отзывы |

### Установка контекста покупателя

Перед выполнением операций от имени покупателя:

```sql
-- Установить контекст (ID покупателя)
SELECT set_customer_context(1);

-- Теперь можно работать только с данными этого покупателя
SELECT * FROM orders;  -- Покажет только заказы покупателя ID=1
```

---

## 📊 Представления (Views)

### `customer_orders_view` — Заказы покупателей

```sql
SELECT * FROM customer_orders_view WHERE customer_id = 1;
```

**Поля:** order_id, order_date, order_status, total_amount, notes, items_count

---

### `products_available_view` — Доступные товары

```sql
SELECT * FROM products_available_view WHERE is_available = true;
```

**Поля:** product_id, sku, name, description, price, brand, category_name, stock_quantity, warehouse_location, is_available

---

### `order_details_view` — Детали заказов (для менеджеров)

```sql
SELECT * FROM order_details_view WHERE order_id = 1;
```

**Поля:** order_id, customer_id, customer_name, customer_email, order_date, order_status, total_amount, product_id, product_name, quantity, price_per_unit, line_total, shipment_status, tracking_number

---

## 🗂️ Структура проекта

```
.
├── docker-compose.yml          # Конфигурация сервисов
├── Dockerfile.postgres         # Образ PostgreSQL
├── schema.sql                  # Схема БД с RBAC
├── init-db.sh                  # Скрипт инициализации
├── alembic/
│   ├── env.py                  # Конфигурация Alembic
│   ├── script.py.mako          # Шаблон миграций
│   └── versions/
│       └── 001_initial_schema.py  # Первая миграция
├── alembic.ini                 # Настройки Alembic
└── pgadmin/
    └── servers.json            # Конфигурация серверов pgAdmin
```

---

## 🔒 Безопасность

⚠️ **Внимание!** Все пароли по умолчанию предназначены только для разработки!

**Обязательно смените в production:**
- `postgres_password`
- `admin_password`
- `manager_password`
- `customer_password`

---

## 🛠️ Миграции (Alembic)

### Применение миграций

```bash
# Установить alembic
pip install alembic sqlalchemy

# Применить все миграции
alembic upgrade head

# Откатить последнюю миграцию
alembic downgrade -1
```

### Создание новой миграции

```bash
# Автосоздание миграции на основе изменений
alembic revision --autogenerate -m "Описание изменений"

# Создать пустую миграцию
alembic revision -m "Описание изменений"
```

---

## 🔍 Диагностика

### Просмотр логов

```bash
# Все логи
docker-compose logs -f

# Только PostgreSQL
docker-compose logs -f postgres

# Только pgAdmin
docker-compose logs -f pgadmin
```

### Подключение к psql внутри контейнера

```bash
docker-compose exec postgres psql -U postgres -d shopdb
```

### Проверка статуса сервисов

```bash
docker-compose ps
```

### Сброс базы данных

```bash
# Остановить и удалить все данные
docker-compose down -v

# Запустить заново
docker-compose up -d
```

---

## 📝 Примеры использования

### Полный цикл заказа

```sql
-- 1. Покупатель оформляет заказ
SELECT set_customer_context(1);
SELECT place_order(1, '[{"product_id": 1, "quantity": 1}, {"product_id": 2, "quantity": 2}]'::jsonb, NULL, 'card', '');

-- 2. Менеджер подтверждает заказ
SELECT confirm_order(1, 1);

-- 3. Менеджер обрабатывает платёж
SELECT process_payment(1, 1);

-- 4. Менеджер отправляет заказ
SELECT ship_order(1, 1, 'CDEK', 'TRACK123', '2024-01-20 18:00:00');

-- 5. Менеджер отмечает доставку
SELECT deliver_order(1, 1);

-- 6. Покупатель оставляет отзыв
SELECT add_review(1, 1, 5, 'Всё отлично!');
```

### Проверка остатков

```sql
SELECT * FROM products_available_view ORDER BY stock_quantity DESC;
```

### История движений товара

```sql
SELECT 
    il.event_date,
    p.name as product,
    il.change_type,
    il.quantity_change,
    il.reference,
    e.full_name as responsible
FROM inventory_logs il
JOIN products p ON il.product_id = p.product_id
LEFT JOIN employees e ON il.employee_id = e.employee_id
ORDER BY il.event_date DESC;
```
