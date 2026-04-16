#!/usr/bin/env bash
#
# Тестовый скрипт для проверки аутентификации
# Задача 3: Базовая аутентификация (JWT)
#

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Настройки
BASE_URL="${BASE_URL:-http://localhost:8000}"
API_PREFIX="/api/v1"

echo "========================================"
echo "ShopEasy - Authentication Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/5] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Тест 1: Регистрация покупателя
echo ""
echo -e "${YELLOW}[2/5] Регистрация покупателя...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "password": "password123",
    "full_name": "Test User",
    "phone": "+79991234567"
  }')

echo "Ответ: $REGISTER_RESPONSE"

REGISTERED_EMAIL=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")

if [ "$REGISTERED_EMAIL" = "testuser@example.com" ]; then
    echo -e "${GREEN}✓ Покупатель зарегистрирован${NC}"
else
    # Может быть уже существует - это ок
    echo -e "${YELLOW}! Покупатель уже существует или ошибка${NC}"
fi

# Тест 2: Вход покупателя
echo ""
echo -e "${YELLOW}[3/5] Вход покупателя (получение токена)...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "password": "password123"
  }')

echo "Ответ: $LOGIN_RESPONSE"

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")
ROLE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('role', ''))" 2>/dev/null || echo "")
USER_TYPE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('user_type', ''))" 2>/dev/null || echo "")

if [ -n "$ACCESS_TOKEN" ]; then
    echo -e "${GREEN}✓ Токен получен${NC}"
    echo "  Role: $ROLE"
    echo "  User type: $USER_TYPE"
else
    echo -e "${RED}✗ Не удалось получить токен${NC}"
    exit 1
fi

# Тест 3: Получение информации о текущем пользователе
echo ""
echo -e "${YELLOW}[4/5] Получение информации о пользователе...${NC}"
ME_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/auth/me" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Ответ: $ME_RESPONSE"

ME_EMAIL=$(echo "$ME_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")

if [ "$ME_EMAIL" = "testuser@example.com" ]; then
    echo -e "${GREEN}✓ Информация о пользователе получена${NC}"
else
    echo -e "${RED}✗ Не удалось получить информацию о пользователе${NC}"
    exit 1
fi

# Тест 4: Вход без токена (должен вернуть 401)
echo ""
echo -e "${YELLOW}[5/5] Проверка защиты endpoint без токена...${NC}"
UNAUTH_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$BASE_URL$API_PREFIX/auth/me")

if [ "$UNAUTH_RESPONSE" = "401" ]; then
    echo -e "${GREEN}✓ Endpoint защищен (401 Unauthorized)${NC}"
else
    echo -e "${RED}✗ Endpoint не защищен (получен код: $UNAUTH_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты аутентификации пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ Регистрация покупателя"
echo "  ✓ Вход (получение JWT токена)"
echo "  ✓ Получение информации о пользователе"
echo "  ✓ Защита endpoint без токена"
echo ""
echo "Access token (для тестов):"
echo "  $ACCESS_TOKEN"
echo ""
