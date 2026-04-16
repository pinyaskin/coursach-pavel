# План разработки ShopEasy Backend (MVP)

## Принципы разработки

1. **Инкрементальность** — после каждой задачи сервис должен запускаться и быть тестируемым
2. **Моки вместо заглушек** — если функционал ещё не готов, мокать поведение, а не оставлять дыры
3. **Тесты сразу** — к каждой задаче пишутся интеграционные тесты и ручные скрипты
4. **Раннее выявление багов** — проверяем работоспособность после каждого шага

## Структура тестов

```
tests/
├── conftest.py              # Фикстуры pytest
├── integration/             # Интеграционные тесты API
│   ├── test_auth.py
│   ├── test_products.py
│   └── ...
└── manual-tests/            # Ручные скрипты для проверки
    ├── 01_health.sh
    ├── 02_auth.sh
    └── ...
```

---

# Этап 1: Фундамент (Задачи 1-4)

## Задача 1: Инициализация проекта и базовая структура

**Цель:** Создать структуру проекта, настроить зависимости, запустить пустой сервер.

### Чек-лист
- [ ] Создать структуру папок проекта
- [ ] Создать `requirements.txt` с зависимостями
- [ ] Создать `app/main.py` с пустым FastAPI приложением
- [ ] Создать `app/config.py` с загрузкой конфигурации из `config.yaml`
- [ ] Подготовить docker compose с настроенной PostgreSQL
- [ ] Создать `app/database.py` с подключением к PostgreSQL
- [ ] Настроить логирование
- [ ] Добавить health-check endpoint (`GET /health`)
- [ ] Написать интеграционный тест на health-check
- [ ] Написать ручной скрипт `manual-tests/01_health.sh`

### Ожидаемый результат
```bash
# Запуск базы данных
docker-compose up -d

# Запуск сервера
uvicorn app.main:app --reload

# Проверка
curl http://localhost:8000/health
# {"status": "ok", "service": "ShopEasy"}
```

### Критерии приёмки
- ✅ Сервер запускается без ошибок
- ✅ Health-check возвращает `{"status": "ok"}`
- ✅ Конфигурация загружается из `config.yaml`
- ✅ Тест `tests/integration/test_health.py` проходит
- ✅ Скрипт `manual-tests/01_health.sh` выполняется успешно

---

## Задача 2: Миграции БД и модели данных

**Цель:** Создать схему БД, настроить Alembic, реализовать модели SQLAlchemy.

### Чек-лист
- [ ] Инициализировать Alembic (`alembic init`)
- [ ] Создать первую миграцию со всеми таблицами из `schema.sql`
- [ ] Создать `app/models/` с SQLAlchemy моделями:
  - `customer.py`
  - `address.py`
  - `employee.py`
  - `supplier.py`
  - `category.py`
  - `product.py`
  - `inventory.py`
  - `inventory_log.py`
  - `order.py`
  - `order_item.py`
  - `payment.py`
  - `shipment.py`
  - `review.py`
- [ ] Настроить импорт всех моделей в `app/models/__init__.py`
- [ ] Применить миграции к БД
- [ ] Написать тест на подключение к БД
- [ ] Написать скрипт `manual-tests/02_db_migration.sh`

### Ожидаемый результат
```bash
# Применение миграций
alembic upgrade head

# Проверка таблиц в БД
psql -U user -d shopeasy -c "\dt"
# Должно показать все 13 таблиц
```

### Критерии приёмки
- ✅ Все таблицы созданы в БД
- ✅ Alembic показывает текущую ревизию
- ✅ Модели SQLAlchemy соответствуют схеме БД
- ✅ Тест на подключение к БД проходит
- ✅ Скрипт миграции выполняется без ошибок

---

## Задача 3: Базовая аутентификация (JWT)

**Цель:** Реализовать систему JWT-токенов, утилиты для хеширования и генерации токенов.

### Чек-лист
- [ ] Создать `app/utils/security.py`:
  - `hash_password()` / `verify_password()` (bcrypt)
  - `create_access_token()` / `create_refresh_token()`
  - `decode_token()`
- [ ] Создать `app/schemas/token.py` (Pydantic схемы для токенов)
- [ ] Создать `app/dependencies/auth.py`:
  - `get_current_user()` зависимость
  - Проверка роли пользователя
- [ ] Добавить endpoint `POST /auth/test-login` (временный, для тестов)
- [ ] Написать тесты на хеширование паролей
- [ ] Написать тесты на генерацию/валидацию токенов
- [ ] Написать скрипт `manual-tests/03_jwt_test.sh`

### Ожидаемый результат
```bash
# Тест генерации токена
curl -X POST http://localhost:8000/api/v1/auth/test-login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@shopeasy.ru", "password": "admin123"}'
# {"access_token": "...", "token_type": "Bearer"}
```

### Критерии приёмки
- ✅ Пароли хешируются bcrypt
- ✅ JWT токены генерируются и валидируются
- ✅ Токен содержит claims: `sub` (email), `role`, `exp`
- ✅ Тесты на security утилиты проходят
- ✅ Скрипт проверки JWT работает

---

## Задача 4: Аутентификация сотрудников через конфиг

**Цель:** Реализовать вход для сотрудников через `employees_auth` из конфига.

### Чек-лист
- [ ] Обновить `app/config.py` для чтения `employees_auth`
- [ ] Создать `app/services/auth_service.py`:
  - `authenticate_employee(email, password)` — проверка по конфигу
  - `get_employee_by_email(email)` — поиск в БД
- [ ] Создать `app/schemas/auth.py` (LoginRequest, TokenResponse)
- [ ] Создать `app/routers/auth.py`:
  - `POST /auth/login` — универсальный вход
- [ ] Обновить `app/dependencies/auth.py` для проверки ролей
- [ ] Написать интеграционные тесты на `/auth/login`
- [ ] Написать скрипт `manual-tests/04_employee_login.sh`

### Ожидаемый результат
```bash
# Вход сотрудника
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@shopeasy.ru", "password": "admin123"}'
# {"access_token": "...", "role": "admin", "user_type": "employee"}
```

### Критерии приёмки
- ✅ Сотрудники входят по данным из конфига
- ✅ После входа находится профиль в таблице `employees`
- ✅ JWT содержит правильную роль из конфига
- ✅ Неправильный пароль возвращает 401
- ✅ Тесты проходят, скрипт работает

---

**Итог этапа 1:** Сервер запущен, БД готова, аутентификация сотрудников работает. Можно тестировать вход и получать токены.

---

# Этап 2: Покупатели и каталог (Задачи 5-9)

## Задача 5: Регистрация и аутентификация покупателей

**Цель:** Реализовать регистрацию покупателей и их вход через БД.

### Чек-лист
- [ ] Создать `app/schemas/customer.py` (CustomerCreate, CustomerResponse)
- [ ] Создать `app/repositories/customer_repo.py`:
  - `create()`, `get_by_email()`, `get_by_id()`
- [ ] Создать `app/services/customer_service.py`:
  - `register_customer()`
  - `authenticate_customer()`
- [ ] Обновить `app/routers/auth.py`:
  - `POST /auth/register` — регистрация покупателя
  - Обновить `POST /auth/login` для покупателей
- [ ] Создать `app/routers/customers.py`:
  - `GET /customers/me` — профиль текущего
  - `PUT /customers/me` — обновление
- [ ] Написать интеграционные тесты
- [ ] Написать скрипт `manual-tests/05_customer_auth.sh`

### Ожидаемый результат
```bash
# Регистрация
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.ru", "password": "pass123", "full_name": "Test User"}'

# Вход
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.ru", "password": "pass123"}'
# {"access_token": "...", "role": "customer", "user_type": "customer"}
```

### Критерии приёмки
- ✅ Покупатели регистрируются и входят
- ✅ Пароли покупателей хешируются в БД
- ✅ `/customers/me` возвращает профиль с токеном покупателя
- ✅ Тесты проходят

---

## Задача 6: Управление адресами

**Цель:** CRUD для адресов доставки покупателей.

### Чек-лист
- [ ] Создать `app/schemas/address.py`
- [ ] Создать `app/repositories/address_repo.py`
- [ ] Создать `app/routers/addresses.py`:
  - `GET /addresses` — список адресов пользователя
  - `POST /addresses` — добавить адрес
  - `GET /addresses/{id}` — детали
  - `PUT /addresses/{id}` — обновить
  - `DELETE /addresses/{id}` — удалить
- [ ] Проверка прав (только свой адрес)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/06_addresses.sh`

---

## Задача 7: Категории товаров

**Цель:** CRUD для категорий (иерархическая структура).

### Чек-лист
- [ ] Создать `app/schemas/category.py`
- [ ] Создать `app/repositories/category_repo.py`
- [ ] Создать `app/routers/categories.py`:
  - `GET /categories` — список (публичный)
  - `POST /categories` — создать (manager+)
  - `GET /categories/{id}` — детали (публичный)
  - `PUT /categories/{id}` — обновить (manager+)
  - `DELETE /categories/{id}` — удалить (admin)
  - `GET /categories/{id}/products` — товары категории
- [ ] Поддержка иерархии (parent_category_id)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/07_categories.sh`

---

## Задача 8: Поставщики

**Цель:** CRUD для поставщиков.

### Чек-лист
- [ ] Создать `app/schemas/supplier.py`
- [ ] Создать `app/repositories/supplier_repo.py`
- [ ] Создать `app/routers/suppliers.py`:
  - `GET /suppliers` — список (manager+)
  - `POST /suppliers` — создать (manager+)
  - `GET /suppliers/{id}` — детали (manager+)
  - `PUT /suppliers/{id}` — обновить (manager+)
  - `DELETE /suppliers/{id}` — удалить (admin)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/08_suppliers.sh`

---

## Задача 9: Товары и каталог

**Цель:** CRUD для товаров, поиск и фильтры.

### Чек-лист
- [ ] Создать `app/schemas/product.py`
- [ ] Создать `app/repositories/product_repo.py`:
  - Методы с фильтрами (category, brand, price range, search)
- [ ] Создать `app/routers/products.py`:
  - `GET /products` — список с фильтрами (публичный)
  - `POST /products` — создать (manager+)
  - `GET /products/{id}` — детали (публичный)
  - `PUT /products/{id}` — обновить (manager+)
  - `DELETE /products/{id}` — удалить (admin)
  - `GET /products/{id}/reviews` — отзывы
- [ ] Query параметры: `category_id`, `brand`, `min_price`, `max_price`, `search`, `sort`
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/09_products.sh`

---

**Итог этапа 2:** Полная аутентификация (сотрудники + покупатели), каталог товаров с фильтрами, категории, поставщики.

---

# Этап 3: Заказы и платежи (Задачи 10-13)

## Задача 10: Склад и инвентарь

**Цель:** Управление остатками товаров, журнал движений.

### Чек-лист
- [ ] Создать `app/schemas/inventory.py`
- [ ] Создать `app/repositories/inventory_repo.py`
- [ ] Создать `app/routers/inventory.py`:
  - `GET /inventory` — все остатки (manager+)
  - `GET /inventory/{product_id}` — остаток товара (manager+)
  - `PUT /inventory/{product_id}` — обновить (manager+)
  - `POST /inventory/logs` — запись в журнал (manager+)
  - `GET /inventory/logs` — история (manager+)
- [ ] Логика изменения остатков с записью в `inventory_logs`
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/10_inventory.sh`

---

## Задача 11: Корзина и заказы

**Цель:** Создание заказов, управление позициями.

### Чек-лист
- [ ] Создать `app/schemas/order.py`
- [ ] Создать `app/schemas/order_item.py`
- [ ] Создать `app/repositories/order_repo.py`
- [ ] Создать `app/services/order_service.py`:
  - `create_order()` — с проверкой наличия
  - `calculate_total()` — расчёт суммы
  - `reserve_inventory()` — резерв товаров
- [ ] Создать `app/routers/orders.py`:
  - `GET /orders` — список (customer: свои, manager+: все)
  - `POST /orders` — создать заказ (customer)
  - `GET /orders/{id}` — детали
  - `PUT /orders/{id}/status` — статус (manager+)
  - `GET /orders/{id}/items` — позиции
  - `POST /orders/{id}/items` — добавить позицию (manager+)
  - `DELETE /orders/{id}/items/{item_id}` — удалить (manager+)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/11_orders.sh`

---

## Задача 12: Платежи

**Цель:** Учёт платежей для заказов.

### Чек-лист
- [ ] Создать `app/schemas/payment.py`
- [ ] Создать `app/repositories/payment_repo.py`
- [ ] Создать `app/services/payment_service.py`:
  - `create_payment()`
  - `confirm_payment()` — обновление статуса
- [ ] Создать `app/routers/payments.py`:
  - `GET /payments` — список (manager+)
  - `POST /orders/{id}/payment` — создать платёж (customer+)
  - `GET /payments/{id}` — детали
  - `PUT /payments/{id}/status` — статус (manager+)
- [ ] Связь с заказами (1:1)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/12_payments.sh`

---

## Задача 13: Отгрузки

**Цель:** Управление доставкой заказов.

### Чек-лист
- [ ] Создать `app/schemas/shipment.py`
- [ ] Создать `app/repositories/shipment_repo.py`
- [ ] Создать `app/services/shipment_service.py`
- [ ] Создать `app/routers/shipments.py`:
  - `GET /shipments` — список (manager+)
  - `POST /orders/{id}/shipment` — создать (manager+)
  - `GET /shipments/{id}` — детали
  - `PUT /shipments/{id}` — обновить (manager+)
  - `PUT /shipments/{id}/status` — статус (manager+)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/13_shipments.sh`

---

**Итог этапа 3:** Полный цикл заказа: создание → оплата → отгрузка → доставка.

---

# Этап 4: Финал (Задачи 14-17)

## Задача 14: Отзывы и рейтинги

**Цель:** Отзывы покупателей о товарах.

### Чек-лист
- [ ] Создать `app/schemas/review.py`
- [ ] Создать `app/repositories/review_repo.py`
- [ ] Создать `app/routers/reviews.py`:
  - `GET /reviews` — список с фильтрами (публичный)
  - `POST /products/{id}/review` — добавить (customer)
  - `GET /reviews/{id}` — детали (публичный)
  - `PUT /reviews/{id}` — обновить (автор/manager)
  - `DELETE /reviews/{id}` — удалить (автор/manager/admin)
- [ ] Проверка: только купившие товар могут писать отзывы
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/14_reviews.sh`

---

## Задача 15: Сотрудники (админка)

**Цель:** CRUD для справочника сотрудников.

### Чек-лист
- [ ] Создать `app/schemas/employee.py`
- [ ] Создать `app/repositories/employee_repo.py`
- [ ] Создать `app/routers/employees.py`:
  - `GET /employees` — список (admin)
  - `POST /employees` — создать (admin)
  - `GET /employees/{id}` — детали (admin)
  - `PUT /employees/{id}` — обновить (admin)
  - `DELETE /employees/{id}` — удалить (admin)
- [ ] Интеграционные тесты
- [ ] Скрипт `manual-tests/15_employees.sh`

---

## Задача 16: Полные интеграционные сценарии

**Цель:** E2E тесты основных сценариев использования.

### Чек-лист
- [ ] Сценарий 1: Регистрация покупателя → Поиск товара → Заказ → Оплата
- [ ] Сценарий 2: Вход менеджера → Управление товарами → Обработка заказа
- [ ] Сценарий 3: Вход админа → Создание сотрудника → Отчёт по заказам
- [ ] Написать `tests/integration/test_scenarios.py`
- [ ] Написать `manual-tests/16_full_scenario.sh`
- [ ] Документировать все endpoints в README

### Сценарий для ручного теста
```bash
# 1. Регистрация покупателя
curl -X POST http://localhost:8000/api/v1/auth/register \
  -d '{"email": "buyer@test.ru", "password": "pass123", "full_name": "Buyer"}'

# 2. Вход
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login \
  -d '{"email": "buyer@test.ru", "password": "pass123"}' | jq -r .access_token)

# 3. Добавить адрес
curl -X POST http://localhost:8000/api/v1/addresses \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"city": "Москва", "street": "ул. Тестовая", "house": "1"}'

# 4. Создать заказ
curl -X POST http://localhost:8000/api/v1/orders \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 2}]}'

# 5. Проверить статус заказа
curl http://localhost:8000/api/v1/orders/1 \
  -H "Authorization: Bearer $TOKEN"
```

---

## Задача 17: Финальная проверка и документация

**Цель:** Подготовить проект к сдаче.

### Чек-лист
- [ ] Прогнать все тесты: `pytest tests/ -v`
- [ ] Прогнать все ручные скрипты: `./manual-tests/run_all.sh`
- [ ] Проверить покрытие тестами (минимум 80% критического пути)
- [ ] Написать README.md:
  - Как запустить
  - Как настроить БД
  - Примеры запросов
  - Список endpoints
- [ ] Создать `docker-compose.yml` (опционально)
- [ ] Подготовить презентацию/демо

---

# Сводная таблица задач

| № | Задача | Этап | Статус | Тесты | Скрипт |
|---|--------|------|--------|-------|--------|
| 1 | Инициализация проекта | 1 | ⬜ | ✅ | ✅ |
| 2 | Миграции БД и модели | 1 | ⬜ | ✅ | ✅ |
| 3 | Базовая аутентификация (JWT) | 1 | ⬜ | ✅ | ✅ |
| 4 | Аутентификация сотрудников | 1 | ⬜ | ✅ | ✅ |
| 5 | Регистрация покупателей | 2 | ⬜ | ✅ | ✅ |
| 6 | Управление адресами | 2 | ⬜ | ✅ | ✅ |
| 7 | Категории товаров | 2 | ⬜ | ✅ | ✅ |
| 8 | Поставщики | 2 | ⬜ | ✅ | ✅ |
| 9 | Товары и каталог | 2 | ⬜ | ✅ | ✅ |
| 10 | Склад и инвентарь | 3 | ⬜ | ✅ | ✅ |
| 11 | Корзина и заказы | 3 | ⬜ | ✅ | ✅ |
| 12 | Платежи | 3 | ⬜ | ✅ | ✅ |
| 13 | Отгрузки | 3 | ⬜ | ✅ | ✅ |
| 14 | Отзывы и рейтинги | 4 | ⬜ | ✅ | ✅ |
| 15 | Сотрудники (админка) | 4 | ⬜ | ✅ | ✅ |
| 16 | Интеграционные сценарии | 4 | ⬜ | ✅ | ✅ |
| 17 | Финальная проверка | 4 | ⬜ | ✅ | ✅ |

---

# Быстрый старт

```bash
# 1. Клонировать и настроить
cd coursach-pavel
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Запустить БД (Docker)
docker-compose up -d db

# 3. Применить миграции
alembic upgrade head

# 4. Запустить сервер
uvicorn app.main:app --reload

# 5. Проверить
./manual-tests/run_all.sh
```

---

# Конвенции

## Именование скриптов тестов
- `manual-tests/NN_description.sh` — где NN номер задачи
- Скрипты должны быть идемпотентными
- Использовать `set -e` для остановки при ошибке

## Формат тестов
```python
# tests/integration/test_example.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_example(client: AsyncClient, auth_token: str):
    response = await client.get(
        "/api/v1/example",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert response.json()["success"] == True
```

## Моки
- Использовать `unittest.mock` для внешних сервисов
- Для БД использовать тестовую БД (не мокать)
- Для JWT использовать реальные токены с тестовыми данными
