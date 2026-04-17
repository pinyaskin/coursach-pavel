#!/usr/bin/env bash
#
# Тестовый скрипт для проверки аутентификации покупателей
# Задача 5: Аутентификация покупателей (только login)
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
echo "ShopEasy Kotlin - Customer Auth Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/4] Проверка доступности сервиса...${NC}"
if curl -s --connect-timeout $TIMEOUT "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Сервис доступен${NC}"
else
    echo -e "${RED}✗ Сервис недоступен. Запустите: cd app-kt && ./gradlew run${NC}"
    exit 1
fi

# Тест 1: Вход покупателя через общий login endpoint
echo ""
echo -e "${YELLOW}[2/4] Тест: Вход покупателя...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@test.ru","password":"password123"}')

echo "Ответ: $LOGIN_RESPONSE"

if echo "$LOGIN_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✓ Покупатель успешно вошёл${NC}"
    CUSTOMER_TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    echo "Access token: ${CUSTOMER_TOKEN:0:50}..."
else
    echo -e "${RED}✗ Ошибка входа покупателя${NC}"
    echo "Примечание: Для теста нужен зарегистрированный покупатель customer@test.ru / password123"
    exit 1
fi

# Тест 2: Получение профиля покупателя
echo ""
echo -e "${YELLOW}[3/4] Тест: Получение профиля покупателя (/customers/me)...${NC}"
if [ -n "$CUSTOMER_TOKEN" ]; then
    PROFILE_RESPONSE=$(curl -s -X GET "$BASE_URL/api/v1/customers/me" \
      -H "Authorization: Bearer $CUSTOMER_TOKEN")
    
    echo "Ответ: $PROFILE_RESPONSE"
    
    if echo "$PROFILE_RESPONSE" | grep -q '"email":"customer@test.ru"'; then
        echo -e "${GREEN}✓ Профиль покупателя получен${NC}"
    else
        echo -e "${RED}✗ Ошибка получения профиля${NC}"
    fi
else
    echo -e "${YELLOW}⊘ Пропущено (нет токена)${NC}"
fi

# Тест 3: Неправильный пароль
echo ""
echo -e "${YELLOW}[4/4] Тест: Неправильный пароль...${NC}"
WRONG_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@test.ru","password":"wrong_password"}')

echo "Ответ: $WRONG_RESPONSE"

if echo "$WRONG_RESPONSE" | grep -q '"success":false'; then
    echo -e "${GREEN}✓ Неправильный пароль отклонён (ошибка ожидаема)${NC}"
else
    echo -e "${RED}✗ Ошибка: неправильный пароль должен возвращать success:false${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Тесты аутентификации завершены!${NC}"
echo "========================================"
echo ""
echo "Тестовые данные:"
echo "  Email: customer@test.ru"
echo "  Пароль: password123"
echo ""
echo "API endpoints:"
echo "  POST /api/v1/auth/login - вход"
echo "  POST /api/v1/auth/refresh - обновление токена"
echo "  GET  /api/v1/auth/me - информация о пользователе"
echo "  GET  /api/v1/customers/me - профиль покупателя"
echo "  PUT  /api/v1/customers/me - обновление профиля"
echo ""
