# План миграции ShopEasy Backend на Kotlin/Micronaut

## Цель
Переписать backend сервис с Python/FastAPI на Kotlin/Micronaut, сохранив полный API контракт и функциональность.

## Технологический стек (Kotlin)

| Компонент | Технология |
|-----------|------------|
| Язык | Kotlin 2.0+ |
| Фреймворк | Micronaut 4.x |
| База данных | PostgreSQL 15+ |
| Миграции БД | Flyway |
| ORM | Micronaut Data JDBC |
| Аутентификация | JWT (micronaut-security-jwt) |
| Тестирование | JUnit 5 + Kotest |
| Сборка | Gradle 8.x |

## Архитектура (Clean Architecture)

```
app-kt/
├── src/main/kotlin/shopeasy/
│   ├── Application.kt                 # Точка входа
│   ├── config/                        # Конфигурация
│   │   ├── AppConfig.kt
│   │   └── DatabaseConfig.kt
│   ├── domain/                        # Доменные модели (entities)
│   │   ├── Customer.kt
│   │   ├── Address.kt
│   │   ├── Employee.kt
│   │   ├── Supplier.kt
│   │   ├── Category.kt
│   │   ├── Product.kt
│   │   ├── Inventory.kt
│   │   ├── Order.kt
│   │   ├── OrderItem.kt
│   │   ├── Payment.kt
│   │   ├── Shipment.kt
│   │   ├── Review.kt
│   │   └── Wishlist.kt
│   ├── repository/                    # Интерфейсы репозиториев
│   │   ├── CustomerRepository.kt
│   │   └── ...
│   ├── infrastructure/                # Инфраструктурный слой
│   │   ├── entity/                    # JPA сущности
│   │   │   ├── CustomerEntity.kt
│   │   │   └── ...
│   │   └── persistence/               # Реализации репозиториев
│   │       ├── CustomerRepositoryImpl.kt
│   │       └── ...
│   ├── service/                       # Бизнес-логика
│   │   ├── AuthService.kt
│   │   ├── CustomerService.kt
│   │   └── ...
│   ├── controller/                    # HTTP контроллеры (API)
│   │   ├── AuthController.kt
│   │   ├── CustomerController.kt
│   │   └── ...
│   ├── dto/                           # DTO схемы
│   │   ├── request/
│   │   │   ├── LoginRequest.kt
│   │   │   └── ...
│   │   └── response/
│   │       ├── TokenResponse.kt
│   │       └── ...
│   ├── security/                      # Безопасность
│   │   ├── JwtTokenProvider.kt
│   │   ├── PasswordEncoder.kt
│   │   └── SecurityRules.kt
│   └── exception/                     # Обработка ошибок
│       ├── ApiException.kt
│       └── GlobalExceptionHandler.kt
├── src/test/kotlin/shopeasy/
│   ├── unit/                          # Unit тесты
│   │   ├── service/
│   │   └── ...
│   └── integration/                   # Интеграционные тесты
│       ├── AuthControllerTest.kt
│       └── ...
├── src/main/resources/
│   ├── application.yml                # Конфигурация Micronaut
│   └── db/migration/                  # Flyway миграции
│       └── V1__initial_schema.sql
├── build.gradle.kts                   # Gradle сборка
└── docker-compose-kt.yml              # Docker для Kotlin версии
```

---

# Этап 1: Фундамент (Задачи 1-4)

## Задача 1: Инициализация проекта Kotlin/Micronaut

**Цель:** Создать структуру проекта, настроить Gradle, зависимости, запустить пустой сервер.

### Чек-лист
- [ ] 1.1 Создать директорию `app-kt/` и структуру пакетов
- [ ] 1.2 Создать `build.gradle.kts` с зависимостями:
  - micronaut-http-server-netty
  - micronaut-security-jwt
  - micronaut-data-jdbc
  - micronaut-jdbc-hikari
  - postgresql driver
  - flyway
  - kotest для тестов
- [ ] 1.3 Создать `settings.gradle.kts`
- [ ] 1.4 Создать `gradle.properties` с версией Kotlin 2.0+
- [ ] 1.5 Создать `Application.kt` с главным классом
- [ ] 1.6 Создать `application.yml` с базовой конфигурацией
- [ ] 1.7 Обновить `docker-compose.yml` для поддержки Kotlin версии
- [ ] 1.8 Создать health-check endpoint (`GET /health`)
- [ ] 1.9 Написать unit тест на Application
- [ ] 1.10 Написать интеграционный тест на health-check
- [ ] 1.11 Создать скрипт `manual-tests/01_health_kt.sh`
- [ ] 1.12 Запустить Docker, выполнить билд, проверить health

### Ожидаемый результат
```bash
cd app-kt
./gradlew build
docker-compose up -d db
./gradlew run
curl http://localhost:8001/health
# {"status":"ok","service":"ShopEasy"}
```

### Критерии приёмки
- ✅ Проект собирается без ошибок: `./gradlew build`
- ✅ Приложение запускается: `./gradlew run`
- ✅ Health-check возвращает `{"status":"ok"}`
- ✅ Unit тесты проходят: `./gradlew test`
- ✅ Интеграционные тесты проходят
- ✅ Скрипт `manual-tests/01_health_kt.sh` выполняется успешно
- ✅ Docker compose с БД запускается

---

## Задача 2: Миграции БД Flyway и доменные модели

**Цель:** Настроить Flyway для миграций, создать доменные модели и JPA сущности.

### Чек-лист
- [ ] 2.1 Создать `src/main/resources/db/migration/V1__initial_schema.sql`
- [ ] 2.2 Настроить Flyway в `application.yml`
- [ ] 2.3 Создать доменные модели в `domain/`:
  - Customer, Address, Employee, Supplier, Category
  - Product, Inventory, InventoryLog
  - Order, OrderItem, Payment, Shipment, Review, Wishlist
- [ ] 2.4 Создать JPA сущности в `infrastructure/entity/`:
  - CustomerEntity, AddressEntity, EmployeeEntity, ...
  - Все сущности с @Entity, @Table, связями @OneToMany, @ManyToOne
- [ ] 2.5 Создать интерфейсы репозиториев в `repository/`
- [ ] 2.6 Создать реализации репозиториев в `infrastructure/persistence/`
- [ ] 2.7 Написать тест на применение миграций
- [ ] 2.8 Написать тест на репозитории
- [ ] 2.9 Создать скрипт `manual-tests/02_db_migration_kt.sh`
- [ ] 2.10 Применить миграции, проверить таблицы в БД

### Ожидаемый результат
```bash
./gradlew flywayMigrate
# Проверка таблиц
docker exec -it shopeasy_db psql -U shopeasy -d shopeasy -c "\dt"
# 13 таблиц
```

### Критерии приёмки
- ✅ Flyway миграции применяются успешно
- ✅ Все 13 таблиц созданы в БД
- ✅ Доменные модели соответствуют схеме БД
- ✅ JPA сущности маппятся на таблицы
- ✅ Репозитории работают (тесты проходят)
- ✅ Скрипт миграции выполняется

---

## Задача 3: JWT аутентификация и безопасность

**Цель:** Реализовать систему JWT-токенов, хеширование паролей.

### Чек-лист
- [x] 3.1 Создать `security/PasswordEncoder.kt` (BCrypt)
- [x] 3.2 Создать `security/JwtTokenProvider.kt`:
  - `generateAccessToken()`, `generateRefreshToken()`
  - `validateToken()`, `getClaimsFromToken()`
- [x] 3.3 Настроить micronaut-security-jwt в `application.yml`
- [x] 3.4 Создать DTO в `dto/request/` и `dto/response/`:
  - LoginRequest, RegisterRequest, TokenResponse
- [x] 3.5 Создать `security/SecurityRules.kt` с аннотациями @Secured
- [x] 3.6 Написать unit тесты на PasswordEncoder
- [x] 3.7 Написать unit тесты на JwtTokenProvider
- [x] 3.8 Создать скрипт `manual-tests/03_jwt_test_kt.sh`

### Ожидаемый результат
```kotlin
// PasswordEncoder
fun hashPassword(password: String): String
fun verifyPassword(password: String, hash: String): Boolean

// JwtTokenProvider
fun generateAccessToken(email: String, role: String, userType: String): String
fun validateToken(token: String): Boolean
```

### Критерии приёмки
- ✅ Пароли хешируются BCrypt
- ✅ JWT токены генерируются и валидируются
- ✅ Токен содержит claims: sub, role, userType, exp
- ✅ Unit тесты на security проходят
- ✅ Скрипт проверки JWT работает

---

## Задача 4: Аутентификация сотрудников через конфиг

**Цель:** Реализовать вход для сотрудников через конфигурацию.

### Чек-лист
- [x] 4.1 Добавить `employees-auth` в `application.yml`
- [x] 4.2 Создать `config/EmployeeAuthConfig.kt` для чтения конфига
- [x] 4.3 Создать `service/AuthService.kt`:
  - `authenticateEmployee()` — проверка по конфигу
  - `authenticateCustomer()` — проверка по БД
  - `authenticate()` — универсальный метод
  - `createTokens()` — генерация токенов
- [x] 4.4 Создать `controller/AuthController.kt`:
  - `POST /auth/login` — универсальный вход
  - `POST /auth/register` — регистрация покупателя
  - `POST /auth/refresh` — обновление токена
  - `GET /auth/me` — информация о пользователе
- [x] 4.5 Создать `exception/GlobalExceptionHandler.kt`
- [x] 4.6 Написать unit тесты на AuthService
- [x] 4.7 Написать интеграционные тесты на AuthController
- [x] 4.8 Создать скрипт `manual-tests/04_employee_login_kt.sh`
- [x] 4.9 Запустить приложение, проверить вход сотрудника

### Ожидаемый результат
```bash
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@shopeasy.ru","password":"admin123"}'
# {"access_token":"...","refresh_token":"...","role":"admin","user_type":"employee"}
```

### Критерии приёмки
- ✅ Сотрудники входят по данным из конфига
- ✅ После входа находится профиль в таблице employees
- ✅ JWT содержит правильную роль
- ✅ Неправильный пароль возвращает 401
- ✅ Unit и интеграционные тесты проходят
- ✅ Скрипт работает

---

# Этап 2: Покупатели и каталог (Задачи 5-9)

## Задача 5: Регистрация и аутентификация покупателей

**Цель:** Реализовать регистрацию покупателей и их вход через БД.

### Чек-лист
- [ ] 5.1 Создать DTO: CustomerCreate, CustomerUpdate, CustomerResponse
- [ ] 5.2 Реализовать CustomerService с методами:
  - `registerCustomer()`
  - `getCustomerById()`
  - `updateCustomer()`
- [ ] 5.3 Обновить AuthService для аутентификации покупателей
- [ ] 5.4 Создать CustomerController:
  - `GET /customers/me`
  - `PUT /customers/me`
- [ ] 5.5 Написать unit тесты на CustomerService
- [ ] 5.6 Написать интеграционные тесты на CustomerController
- [ ] 5.7 Создать скрипт `manual-tests/05_customer_auth_kt.sh`
- [ ] 5.8 Проверить регистрацию и вход покупателя

### Критерии приёмки
- ✅ Покупатели регистрируются и входят
- ✅ Пароли хешируются в БД
- ✅ `/customers/me` возвращает профиль
- ✅ Все тесты проходят
- ✅ Скрипт работает

---

## Задача 6: Управление адресами

**Цель:** CRUD для адресов доставки.

### Чек-лист
- [ ] 6.1 Создать DTO: AddressCreate, AddressUpdate, AddressResponse
- [ ] 6.2 Создать AddressService
- [ ] 6.3 Создать AddressRepository
- [ ] 6.4 Создать AddressController:
  - `GET /addresses`
  - `POST /addresses`
  - `GET /addresses/{id}`
  - `PUT /addresses/{id}`
  - `DELETE /addresses/{id}`
- [ ] 6.5 Проверка прав (только свой адрес)
- [ ] 6.6 Unit тесты на AddressService
- [ ] 6.7 Интеграционные тесты на AddressController
- [ ] 6.8 Скрипт `manual-tests/06_addresses_kt.sh`

---

## Задача 7: Категории товаров

**Цель:** CRUD для категорий с иерархией.

### Чек-лист
- [ ] 7.1 Создать DTO: CategoryCreate, CategoryUpdate, CategoryResponse
- [ ] 7.2 Создать CategoryService
- [ ] 7.3 Создать CategoryRepository
- [ ] 7.4 Создать CategoryController:
  - `GET /categories` (публичный)
  - `POST /categories` (manager+)
  - `GET /categories/{id}` (публичный)
  - `PUT /categories/{id}` (manager+)
  - `DELETE /categories/{id}` (admin)
  - `GET /categories/{id}/products`
- [ ] 7.5 Поддержка иерархии (parentCategoryId)
- [ ] 7.6 Unit тесты
- [ ] 7.7 Интеграционные тесты
- [ ] 7.8 Скрипт `manual-tests/07_categories_kt.sh`

---

## Задача 8: Поставщики

**Цель:** CRUD для поставщиков.

### Чек-лист
- [ ] 8.1 Создать DTO: SupplierCreate, SupplierUpdate, SupplierResponse
- [ ] 8.2 Создать SupplierService
- [ ] 8.3 Создать SupplierRepository
- [ ] 8.4 Создать SupplierController:
  - `GET /suppliers` (manager+)
  - `POST /suppliers` (manager+)
  - `GET /suppliers/{id}` (manager+)
  - `PUT /suppliers/{id}` (manager+)
  - `DELETE /suppliers/{id}` (admin)
- [ ] 8.5 Unit тесты
- [ ] 8.6 Интеграционные тесты
- [ ] 8.7 Скрипт `manual-tests/08_suppliers_kt.sh`

---

## Задача 9: Товары и каталог

**Цель:** CRUD для товаров с поиском и фильтрами.

### Чек-лист
- [ ] 9.1 Создать DTO: ProductCreate, ProductUpdate, ProductResponse
- [ ] 9.2 Создать ProductRepository с методами фильтрации:
  - findByCategoryId, findByBrand
  - findByPriceBetween, searchByName
- [ ] 9.3 Создать ProductService
- [ ] 9.4 Создать ProductController:
  - `GET /products` с query параметрами
  - `POST /products` (manager+)
  - `GET /products/{id}`
  - `PUT /products/{id}` (manager+)
  - `DELETE /products/{id}` (admin)
  - `GET /products/{id}/reviews`
- [ ] 9.5 Query параметры: category, brand, minPrice, maxPrice, search, sort
- [ ] 9.6 Unit тесты на ProductService
- [ ] 9.7 Интеграционные тесты на ProductController
- [ ] 9.8 Скрипт `manual-tests/09_products_kt.sh`

---

# Этап 3: Заказы и платежи (Задачи 10-13)

## Задача 10: Склад и инвентарь

**Цель:** Управление остатками товаров, журнал движений.

### Чек-лист
- [ ] 10.1 Создать DTO: InventoryResponse, InventoryLogCreate
- [ ] 10.2 Создать InventoryService с логикой:
  - `updateQuantity()`
  - `logMovement()`
- [ ] 10.3 Создать InventoryRepository, InventoryLogRepository
- [ ] 10.4 Создать InventoryController:
  - `GET /inventory` (manager+)
  - `GET /inventory/{productId}` (manager+)
  - `PUT /inventory/{productId}` (manager+)
  - `POST /inventory/logs` (manager+)
  - `GET /inventory/logs` (manager+)
- [ ] 10.5 Unit тесты
- [ ] 10.6 Интеграционные тесты
- [ ] 10.7 Скрипт `manual-tests/10_inventory_kt.sh`

---

## Задача 11: Корзина и заказы

**Цель:** Создание заказов, управление позициями.

### Чек-лист
- [ ] 11.1 Создать DTO: OrderCreate, OrderResponse, OrderItemCreate
- [ ] 11.2 Создать OrderService с бизнес-логикой:
  - `createOrder()` — с проверкой наличия
  - `calculateTotal()` — расчёт суммы
  - `reserveInventory()` — резерв товаров
- [ ] 11.3 Создать OrderRepository, OrderItemRepository
- [ ] 11.4 Создать OrderController:
  - `GET /orders` (customer: свои, manager+: все)
  - `POST /orders` (customer)
  - `GET /orders/{id}`
  - `PUT /orders/{id}/status` (manager+)
  - `GET /orders/{id}/items`
  - `POST /orders/{id}/items` (manager+)
  - `DELETE /orders/{id}/items/{itemId}` (manager+)
- [ ] 11.5 Unit тесты на OrderService
- [ ] 11.6 Интеграционные тесты
- [ ] 11.7 Скрипт `manual-tests/11_orders_kt.sh`

---

## Задача 12: Платежи

**Цель:** Учёт платежей для заказов.

### Чек-лист
- [ ] 12.1 Создать DTO: PaymentCreate, PaymentResponse
- [ ] 12.2 Создать PaymentService:
  - `createPayment()`
  - `confirmPayment()`
- [ ] 12.3 Создать PaymentRepository
- [ ] 12.4 Создать PaymentController:
  - `GET /payments` (manager+)
  - `POST /orders/{id}/payment` (customer+)
  - `GET /payments/{id}`
  - `PUT /payments/{id}/status` (manager+)
- [ ] 12.5 Unit тесты
- [ ] 12.6 Интеграционные тесты
- [ ] 12.7 Скрипт `manual-tests/12_payments_kt.sh`

---

## Задача 13: Отгрузки

**Цель:** Управление доставкой заказов.

### Чек-лист
- [ ] 13.1 Создать DTO: ShipmentCreate, ShipmentResponse
- [ ] 13.2 Создать ShipmentService
- [ ] 13.3 Создать ShipmentRepository
- [ ] 13.4 Создать ShipmentController:
  - `GET /shipments` (manager+)
  - `POST /orders/{id}/shipment` (manager+)
  - `GET /shipments/{id}`
  - `PUT /shipments/{id}` (manager+)
  - `PUT /shipments/{id}/status` (manager+)
- [ ] 13.5 Unit тесты
- [ ] 13.6 Интеграционные тесты
- [ ] 13.7 Скрипт `manual-tests/13_shipments_kt.sh`

---

# Этап 4: Финал (Задачи 14-17)

## Задача 14: Отзывы и рейтинги

**Цель:** Отзывы покупателей о товарах.

### Чек-лист
- [ ] 14.1 Создать DTO: ReviewCreate, ReviewUpdate, ReviewResponse
- [ ] 14.2 Создать ReviewService с проверкой:
  - Только купившие товар могут писать отзывы
  - Один отзыв на товар от покупателя
- [ ] 14.3 Создать ReviewRepository
- [ ] 14.4 Создать ReviewController:
  - `GET /reviews` с фильтрами (публичный)
  - `POST /products/{id}/review` (customer)
  - `GET /reviews/{id}` (публичный)
  - `PUT /reviews/{id}` (автор/manager)
  - `DELETE /reviews/{id}` (автор/manager/admin)
- [ ] 14.5 Unit тесты
- [ ] 14.6 Интеграционные тесты
- [ ] 14.7 Скрипт `manual-tests/14_reviews_kt.sh`

---

## Задача 15: Сотрудники (админка)

**Цель:** CRUD для справочника сотрудников.

### Чек-лист
- [ ] 15.1 Создать DTO: EmployeeCreate, EmployeeUpdate, EmployeeResponse
- [ ] 15.2 Создать EmployeeService
- [ ] 15.3 Создать EmployeeRepository
- [ ] 15.4 Создать EmployeeController:
  - `GET /employees` (admin)
  - `POST /employees` (admin)
  - `GET /employees/{id}` (admin)
  - `PUT /employees/{id}` (admin)
  - `DELETE /employees/{id}` (admin)
- [ ] 15.5 Unit тесты
- [ ] 15.6 Интеграционные тесты
- [ ] 15.7 Скрипт `manual-tests/15_employees_kt.sh`

---

## Задача 16: Полные интеграционные сценарии

**Цель:** E2E тесты основных сценариев.

### Чек-лист
- [ ] 16.1 Сценарий 1: Регистрация → Поиск товара → Заказ → Оплата
- [ ] 16.2 Сценарий 2: Вход менеджера → Управление товарами
- [ ] 16.3 Сценарий 3: Вход админа → Создание сотрудника
- [ ] 16.4 Написать `src/test/kotlin/shopeasy/integration/ScenarioTest.kt`
- [ ] 16.5 Написать `manual-tests/16_full_scenario_kt.sh`
- [ ] 16.6 Обновить README.md с инструкциями для Kotlin версии

---

## Задача 17: Финальная проверка

**Цель:** Подготовить проект к сдаче.

### Чек-лист
- [ ] 17.1 Прогнать все тесты: `./gradlew test`
- [ ] 17.2 Прогнать все ручные скрипты
- [ ] 17.3 Проверить покрытие тестами (минимум 80%)
- [ ] 17.4 Создать README-kt.md:
  - Как запустить
  - Как настроить БД
  - Примеры запросов
- [ ] 17.5 Проверить docker-compose-kt.yml
- [ ] 17.6 Финальный билд: `./gradlew build`

---

# Сводная таблица задач

| № | Задача | Этап | Статус | Unit тесты | Integration тесты | Ручной скрипт |
|---|--------|------|--------|------------|-------------------|---------------|
| 1 | Инициализация проекта | 1 | ✅ | ✅ | ✅ | ✅ |
| 2 | Миграции БД и модели | 1 | ✅ | ✅ | ✅ | ✅ |
| 3 | Базовая аутентификация (JWT) | 1 | ✅ | ✅ | ⬜ | ✅ |
| 4 | Аутентификация сотрудников | 1 | ✅ | ✅ | ⬜ | ✅ |
| 5 | Регистрация покупателей | 2 | ⬜ | ✅ | ✅ | ✅ |
| 6 | Управление адресами | 2 | ⬜ | ✅ | ✅ | ✅ |
| 7 | Категории товаров | 2 | ⬜ | ✅ | ✅ | ✅ |
| 8 | Поставщики | 2 | ⬜ | ✅ | ✅ | ✅ |
| 9 | Товары и каталог | 2 | ⬜ | ✅ | ✅ | ✅ |
| 10 | Склад и инвентарь | 3 | ⬜ | ✅ | ✅ | ✅ |
| 11 | Корзина и заказы | 3 | ⬜ | ✅ | ✅ | ✅ |
| 12 | Платежи | 3 | ⬜ | ✅ | ✅ | ✅ |
| 13 | Отгрузки | 3 | ⬜ | ✅ | ✅ | ✅ |
| 14 | Отзывы и рейтинги | 4 | ⬜ | ✅ | ✅ | ✅ |
| 15 | Сотрудники (админка) | 4 | ⬜ | ✅ | ✅ | ✅ |
| 16 | Интеграционные сценарии | 4 | ⬜ | ✅ | ✅ | ✅ |
| 17 | Финальная проверка | 4 | ⬜ | ✅ | ✅ | ✅ |

---

# Быстрый старт

```bash
# 1. Перейти в директорию Kotlin проекта
cd app-kt

# 2. Запустить БД (Docker)
docker-compose -f docker-compose-kt.yml up -d db

# 3. Применить миграции
./gradlew flywayMigrate

# 4. Запустить сервер
./gradlew run

# 5. Проверить
./manual-tests/01_health_kt.sh
```

---

# Конвенции

## Именование
- DTO: `*Request`, `*Response` в `dto/request`, `dto/response`
- Сервисы: `*Service` с бизнес-логикой
- Репозитории: `*Repository` интерфейсы + `*RepositoryImpl` реализации
- Контроллеры: `*Controller` с `@Controller` аннотацией
- Сущности: `*Entity` с JPA аннотациями
- Доменные модели: чистые data class без аннотаций

## Тесты
- Unit тесты сервисов: `*ServiceTest.kt` с Mockk
- Интеграционные тесты: `*ControllerTest.kt` с @MicronautTest
- Ручные скрипты: `manual-tests/NN_description_kt.sh`

## API Контракт
- Base URL: `/api/v1`
- Все endpoints должны соответствовать оригинальному контракту
- Формат ответов: JSON с полями `success`, `data`, `error`

---

# API Contract (сохраняется)

| Endpoint | Method | Access |
|----------|--------|--------|
| /health | GET | Public |
| /auth/login | POST | Public |
| /auth/register | POST | Public |
| /auth/refresh | POST | Public |
| /auth/me | GET | Authenticated |
| /customers/me | GET, PUT | Customer+ |
| /addresses | GET, POST | Customer+ |
| /addresses/{id} | GET, PUT, DELETE | Customer+ |
| /categories | GET, POST | Public, Manager+ |
| /categories/{id} | GET, PUT, DELETE | Public, Manager+, Admin |
| /suppliers | GET, POST | Manager+ |
| /suppliers/{id} | GET, PUT, DELETE | Manager+, Admin |
| /products | GET, POST | Public, Manager+ |
| /products/{id} | GET, PUT, DELETE | Public, Manager+, Admin |
| /inventory | GET | Manager+ |
| /inventory/{productId} | GET, PUT | Manager+ |
| /inventory/logs | GET, POST | Manager+ |
| /orders | GET, POST | Customer+, Customer |
| /orders/{id} | GET | Customer+ |
| /orders/{id}/status | PUT | Manager+ |
| /orders/{id}/items | GET, POST, DELETE | Customer+, Manager+ |
| /payments | GET | Manager+ |
| /orders/{id}/payment | POST | Customer+ |
| /payments/{id} | GET | Customer+ |
| /payments/{id}/status | PUT | Manager+ |
| /shipments | GET | Manager+ |
| /orders/{id}/shipment | POST | Manager+ |
| /shipments/{id} | GET | Customer+ |
| /shipments/{id}/status | PUT | Manager+ |
| /reviews | GET | Public |
| /products/{id}/review | POST | Customer |
| /reviews/{id} | GET, PUT, DELETE | Public, Author/Manager, Admin |
| /employees | GET, POST | Admin |
| /employees/{id} | GET, PUT, DELETE | Admin |
