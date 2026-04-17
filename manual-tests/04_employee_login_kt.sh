#!/usr/bin/env bash
#
# Тестовый скрипт для проверки аутентификации сотрудников
# Задача 4: Аутентификация сотрудников через конфиг
#

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Настройки
BASE_URL="${BASE_URL:-http://localhost:8001}"
TIMEOUT=10

echo "========================================"
echo "ShopEasy Kotlin - Employee Login Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/5] Проверка доступности сервиса...${NC}"
if curl -s --connect-timeout $TIMEOUT "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Сервис доступен${NC}"
else
    echo -e "${RED}✗ Сервис недоступен. Запустите: cd app-kt && ./gradlew run${NC}"
    exit 1
fi

# Тест 1: Вход администратора
echo ""
echo -e "${YELLOW}[2/5] Тест: Вход администратора...${NC}"
ADMIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@shopeasy.ru","password":"admin123"}')

echo "Ответ: $ADMIN_RESPONSE"

if echo "$ADMIN_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✓ Администратор успешно вошёл${NC}"
    ADMIN_TOKEN=$(echo "$ADMIN_RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    echo "Access token: ${ADMIN_TOKEN:0:50}..."
else
    echo -e "${RED}✗ Ошибка входа администратора${NC}"
    echo "Проверьте конфигурацию employees-auth в application.yml"
fi

# Тест 2: Вход менеджера
echo ""
echo -e "${YELLOW}[3/5] Тест: Вход менеджера...${NC}"
MANAGER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"manager@shopeasy.ru","password":"manager123"}')

echo "Ответ: $MANAGER_RESPONSE"

if echo "$MANAGER_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✓ Менеджер успешно вошёл${NC}"
    MANAGER_TOKEN=$(echo "$MANAGER_RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    echo "Access token: ${MANAGER_TOKEN:0:50}..."
else
    echo -e "${RED}✗ Ошибка входа менеджера${NC}"
fi

# Тест 3: Неправильный пароль
echo ""
echo -e "${YELLOW}[4/5] Тест: Неправильный пароль...${NC}"
WRONG_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@shopeasy.ru","password":"wrong_password"}')

echo "Ответ: $WRONG_RESPONSE"

if echo "$WRONG_RESPONSE" | grep -q '"success":false'; then
    echo -e "${GREEN}✓ Неправильный пароль отклонён (ошибка ожидаема)${NC}"
else
    echo -e "${RED}✗ Ошибка: неправильный пароль должен возвращать success:false${NC}"
fi

# Тест 4: Получение информации о пользователе
echo ""
echo -e "${YELLOW}[5/5] Тест: Получение информации о пользователе...${NC}"
if [ -n "$ADMIN_TOKEN" ]; then
    ME_RESPONSE=$(curl -s -X GET "$BASE_URL/api/v1/auth/me" \
      -H "Authorization: Bearer $ADMIN_TOKEN")
    
    echo "Ответ: $ME_RESPONSE"
    
    if echo "$ME_RESPONSE" | grep -q '"email":"admin@shopeasy.ru"'; then
        echo -e "${GREEN}✓ Информация о пользователе получена${NC}"
    else
        echo -e "${RED}✗ Ошибка получения информации о пользователе${NC}"
    fi
else
    echo -e "${YELLOW}⊘ Пропущено (нет токена администратора)${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Тесты аутентификации завершены!${NC}"
echo "========================================"
echo ""
echo "Конфигурация сотрудников:"
echo "  - admin@shopeasy.ru / admin123 (role: admin)"
echo "  - manager@shopeasy.ru / manager123 (role: manager)"
echo ""
echo "API endpoints:"
echo "  POST /api/v1/auth/login - вход"
echo "  POST /api/v1/auth/register - регистрация покупателя"
echo "  POST /api/v1/auth/refresh - обновление токена"
echo "  GET  /api/v1/auth/me - информация о пользователе"
echo ""
