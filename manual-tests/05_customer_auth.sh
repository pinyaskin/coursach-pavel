#!/usr/bin/env bash
#
# Тестовый скрипт для проверки регистрации и аутентификации покупателей
# Задача 5: Регистрация и аутентификация покупателей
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

# Генерация уникального email
TIMESTAMP=$(date +%s)
TEST_EMAIL="customer_${TIMESTAMP}@test.ru"
TEST_PASSWORD="password123"
TEST_NAME="Test Customer"

echo "========================================"
echo "ShopEasy - Customer Authentication Test"
echo "========================================"
echo ""
echo "Test email: $TEST_EMAIL"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/6] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Тест 1: Регистрация покупателя
echo ""
echo -e "${YELLOW}[2/6] Регистрация покупателя...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"$TEST_PASSWORD\",
    \"full_name\": \"$TEST_NAME\",
    \"phone\": \"+79991234567\"
  }")

echo "Ответ: $REGISTER_RESPONSE"

REGISTERED_EMAIL=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")

if [ "$REGISTERED_EMAIL" = "$TEST_EMAIL" ]; then
    echo -e "${GREEN}✓ Покупатель зарегистрирован${NC}"
else
    echo -e "${RED}✗ Ошибка регистрации${NC}"
    exit 1
fi

# Тест 2: Вход покупателя
echo ""
echo -e "${YELLOW}[3/6] Вход покупателя (получение токена)...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"$TEST_PASSWORD\"
  }")

echo "Ответ: $LOGIN_RESPONSE"

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")
ROLE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('role', ''))" 2>/dev/null || echo "")
USER_TYPE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('user_type', ''))" 2>/dev/null || echo "")

if [ -n "$ACCESS_TOKEN" ] && [ "$ROLE" = "customer" ] && [ "$USER_TYPE" = "customer" ]; then
    echo -e "${GREEN}✓ Токен получен${NC}"
    echo "  Role: $ROLE"
    echo "  User type: $USER_TYPE"
else
    echo -e "${RED}✗ Не удалось получить токен или неверные данные${NC}"
    exit 1
fi

# Тест 3: Получение профиля покупателя
echo ""
echo -e "${YELLOW}[4/6] Получение профиля покупателя...${NC}"
PROFILE_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/customers/me" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Ответ: $PROFILE_RESPONSE"

PROFILE_EMAIL=$(echo "$PROFILE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")
PROFILE_NAME=$(echo "$PROFILE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('full_name', ''))" 2>/dev/null || echo "")

if [ "$PROFILE_EMAIL" = "$TEST_EMAIL" ] && [ "$PROFILE_NAME" = "$TEST_NAME" ]; then
    echo -e "${GREEN}✓ Профиль получен${NC}"
else
    echo -e "${RED}✗ Не удалось получить профиль${NC}"
    exit 1
fi

# Тест 4: Обновление профиля
echo ""
echo -e "${YELLOW}[5/6] Обновление профиля...${NC}"
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL$API_PREFIX/customers/me" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{
    \"full_name\": \"Updated Customer Name\",
    \"phone\": \"+79999999999\"
  }")

echo "Ответ: $UPDATE_RESPONSE"

UPDATED_NAME=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('full_name', ''))" 2>/dev/null || echo "")
UPDATED_PHONE=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('phone', ''))" 2>/dev/null || echo "")

if [ "$UPDATED_NAME" = "Updated Customer Name" ] && [ "$UPDATED_PHONE" = "+79999999999" ]; then
    echo -e "${GREEN}✓ Профиль обновлен${NC}"
else
    echo -e "${RED}✗ Не удалось обновить профиль${NC}"
    exit 1
fi

# Тест 5: Проверка что сотрудник не может получить доступ к профилю покупателя
echo ""
echo -e "${YELLOW}[6/6] Проверка защиты от сотрудников...${NC}"

# Входим как сотрудник
ADMIN_LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@shopeasy.ru",
    "password": "admin123"
  }')

ADMIN_TOKEN=$(echo "$ADMIN_LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")

# Пытаемся получить профиль покупателя
FORBIDDEN_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$BASE_URL$API_PREFIX/customers/me" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

if [ "$FORBIDDEN_RESPONSE" = "403" ]; then
    echo -e "${GREEN}✓ Доступ сотрудника заблокирован (403 Forbidden)${NC}"
else
    echo -e "${RED}✗ Сотрудник получил доступ (код: $FORBIDDEN_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты аутентификации покупателей пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ Регистрация покупателя"
echo "  ✓ Вход (получение JWT токена)"
echo "  ✓ Получение профиля покупателя"
echo "  ✓ Обновление профиля"
echo "  ✓ Защита от доступа сотрудников"
echo ""
echo "Access token (для тестов):"
echo "  $ACCESS_TOKEN"
echo ""
