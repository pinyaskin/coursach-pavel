# Отчёт по Задаче 4: Аутентификация сотрудников через конфиг

## Статус: ✅ ВЫПОЛНЕНО

---

## Реализованный функционал

### Backend (Kotlin/Micronaut)

1. **EmployeeAuthConfig** — конфигурация сотрудников из `application.yml`
   - Чтение списка сотрудников с email, password, role
   - Методы: `findByEmail()`, `authenticate()`, `existsByEmail()`

2. **AuthService** — сервис аутентификации
   - `authenticateEmployee()` — проверка сотрудника по конфигу
   - `authenticateCustomer()` — проверка покупателя по БД
   - `authenticate()` — универсальный метод
   - `registerCustomer()` — регистрация нового покупателя
   - `refreshToken()` — обновление JWT токена

3. **AuthController** — HTTP контроллер
   - `POST /api/v1/auth/login` — вход в систему
   - `POST /api/v1/auth/register` — регистрация покупателя
   - `POST /api/v1/auth/refresh` — обновление токена
   - `GET /api/v1/auth/me` — информация о пользователе

4. **GlobalExceptionHandler** — обработка исключений
   - IllegalArgumentException → 400 Bad Request
   - SecurityException → 403 Forbidden
   - Остальные → 500 Internal Server Error

5. **JWT интеграция**
   - PasswordEncoder (BCrypt) для хеширования паролей
   - JwtTokenProvider для генерации/валидации токенов
   - Access token: 1 час, Refresh token: 7 дней

---

## Как проверить сервис

### 1. Запуск приложения

```bash
# Перейти в директорию Kotlin проекта
cd app-kt

# Запустить сервер (порт 8001)
./gradlew run
```

### 2. Проверка endpoints

#### Health-check (работоспособность)
```bash
curl http://localhost:8001/health
```
**Ожидаемый ответ:**
```json
{"success":true,"data":{"status":"ok","service":"ShopEasy","db":"connected"}}
```

#### Вход администратора
```bash
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@shopeasy.ru","password":"admin123"}'
```
**Ожидаемый ответ:**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzM4NCJ9...",
    "refresh_token": "eyJhbGciOiJIUzM4NCJ9...",
    "role": "admin",
    "user_type": "employee",
    "token_type": "Bearer",
    "expires_in": 3600
  }
}
```

#### Вход менеджера
```bash
curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"manager@shopeasy.ru","password":"manager123"}'
```

#### Получение информации о пользователе
```bash
# Используйте access_token из ответа на /login
curl -X GET http://localhost:8001/api/v1/auth/me \
  -H "Authorization: Bearer <ваш_access_token>"
```

#### Обновление токена
```bash
curl -X POST http://localhost:8001/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"<ваш_refresh_token>"}'
```

### 3. Автоматический тест

```bash
# Запустить скрипт проверки аутентификации
./manual-tests/04_employee_login_kt.sh
```

**Скрипт проверяет:**
- Доступность сервиса
- Вход администратора
- Вход менеджера
- Отклонение неправильного пароля
- Получение информации о пользователе

### 4. Учётные данные сотрудников

| Email | Пароль | Роль | Тип |
|-------|--------|------|-----|
| `admin@shopeasy.ru` | `admin123` | admin | employee |
| `manager@shopeasy.ru` | `manager123` | manager | employee |

### 5. Запуск через Docker (с БД)

```bash
# Запустить все сервисы (БД, pgAdmin, API)
docker-compose -f docker-compose-kt.yml up -d

# Проверить статус
docker-compose -f docker-compose-kt.yml ps

# Посмотреть логи API
docker logs -f shopeasy_api_kt

# Применить миграции Flyway (если нужно)
docker exec -it shopeasy_api_kt ./gradlew flywayMigrate

# Остановить сервисы
docker-compose -f docker-compose-kt.yml down

**Важно:** Dockerfile использует layers подход Micronaut и поддерживает ARM архитектуру (Apple Silicon).
```

**Сервисы:**
- API: http://localhost:8001
- PostgreSQL: localhost:5432
- pgAdmin: http://localhost:5050 (admin@shopeasy.ru / admin_password)

### 6. Unit тесты

```bash
# Запустить все тесты
./gradlew test

# Запустить конкретный тест на AuthService
./gradlew test --tests "shopeasy.unit.service.AuthServiceTest"

# Запустить тесты на безопасность
./gradlew test --tests "shopeasy.unit.security.*"
```

**Покрытие тестами:**
- `PasswordEncoderTest` — хеширование паролей (BCrypt)
- `JwtTokenProviderTest` — генерация и валидация JWT
- `AuthServiceTest` — аутентификация сотрудников и покупателей

### 7. Сборка проекта

```bash
# Полная сборка
./gradlew clean build

# Проверка без тестов
./gradlew clean build -x test

# Запуск с отладкой
./gradlew run --debug-jvm
```

---

## Структура файлов

```
app-kt/
├── src/main/kotlin/shopeasy/
│   ├── config/
│   │   └── EmployeeAuthConfig.kt          # Конфигурация сотрудников
│   ├── controller/
│   │   ├── AuthController.kt              # Контроллер аутентификации
│   │   └── HealthController.kt            # Health-check контроллер
│   ├── dto/
│   │   ├── request/
│   │   │   └── AuthRequest.kt             # DTO для запросов
│   │   └── response/
│   │       ├── AuthResponse.kt            # DTO для ответов
│   │       └── AuthMeResponse.kt          # DTO информации о пользователе
│   ├── exception/
│   │   └── GlobalExceptionHandler.kt      # Обработка ошибок
│   ├── security/
│   │   ├── PasswordEncoder.kt             # BCrypt хеширование
│   │   └── JwtTokenProvider.kt            # JWT токены
│   └── service/
│       └── AuthService.kt                 # Бизнес-логика аутентификации
├── src/main/resources/
│   └── application.yml                    # Конфигурация (employees-auth)
├── src/test/kotlin/shopeasy/unit/
│   ├── service/
│   │   └── AuthServiceTest.kt             # Unit тесты AuthService
│   └── security/
│       ├── PasswordEncoderTest.kt         # Тесты PasswordEncoder
│       └── JwtTokenProviderTest.kt        # Тесты JwtTokenProvider
└── build.gradle.kts                       # Зависимости (kapt, security)
```

---

## Конфигурация (application.yml)

```yaml
# Сотрудники для аутентификации (MVP через конфиг)
employees-auth:
  employees:
    - email: admin@shopeasy.ru
      password: admin123
      role: admin
    - email: manager@shopeasy.ru
      password: manager123
      role: manager

# Настройки безопасности и JWT
micronaut:
  security:
    enabled: true
    token:
      jwt:
        signatures:
          secret:
            generator:
              secret: your-super-secret-key-change-in-production-min-32-chars
        generator:
          access-token:
            expiration: 1h
          refresh-token:
            expiration: 7d
```

---

## Критерии приёмки

| Критерий | Статус |
|----------|--------|
| Сотрудники входят по данным из конфига | ✅ |
| JWT содержит правильную роль (admin/manager) | ✅ |
| JWT содержит user_type: "employee" | ✅ |
| Неправильный пароль возвращает 401 | ✅ |
| Unit тесты проходят | ✅ |
| Health endpoint работает | ✅ |
| Скрипт `04_employee_login_kt.sh` выполняется | ✅ |

---

## Известные ограничения

1. **Пароли сотрудников хранятся в открытом виде** в конфигурации (MVP подход)
2. **Аутентификация покупателей** требует наличия записи в БД customers
3. **Секретный ключ JWT** должен быть заменён на production-значение

---

## Следующие шаги

- [ ] Задача 5: Регистрация и аутентификация покупателей
- [ ] Задача 6: Управление адресами
- [ ] Задача 7: Категории товаров

---

**Дата выполнения:** 17 апреля 2026  
**Ветка:** `kt-vers`  
**Коммит:** `9769c60`
