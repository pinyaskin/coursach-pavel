#!/usr/bin/env bash
#
# Тестовый скрипт для проверки управления адресами
# Задача 6: Управление адресами (CRUD)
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
TEST_EMAIL="address_test_${TIMESTAMP}@test.ru"
TEST_PASSWORD="password123"

echo "========================================"
echo "ShopEasy - Address Management Test"
echo "========================================"
echo ""
echo "Test email: $TEST_EMAIL"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/7] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Регистрация и вход
echo ""
echo -e "${YELLOW}[2/7] Регистрация и вход...${NC}"

# Регистрируемся
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"$TEST_PASSWORD\",
    \"full_name\": \"Address Test User\"
  }")

REGISTERED_EMAIL=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")

if [ "$REGISTERED_EMAIL" != "$TEST_EMAIL" ]; then
    echo -e "${RED}✗ Ошибка регистрации${NC}"
    exit 1
fi

# Входим
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"password\": \"$TEST_PASSWORD\"
  }")

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")

if [ -z "$ACCESS_TOKEN" ]; then
    echo -e "${RED}✗ Не удалось получить токен${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Токен получен${NC}"

# Тест 1: Создание адреса доставки
echo ""
echo -e "${YELLOW}[3/7] Создание адреса доставки...${NC}"
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/addresses" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "country": "Россия",
    "city": "Москва",
    "street": "ул. Пушкина",
    "house": "10",
    "apartment": "25",
    "postal_code": "101000",
    "address_type": "delivery"
  }')

echo "Ответ: $CREATE_RESPONSE"

ADDRESS_ID=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('address_id', ''))" 2>/dev/null || echo "")
CITY=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('city', ''))" 2>/dev/null || echo "")

if [ "$ADDRESS_ID" != "" ] && [ "$CITY" = "Москва" ]; then
    echo -e "${GREEN}✓ Адрес создан (ID: $ADDRESS_ID)${NC}"
else
    echo -e "${RED}✗ Ошибка создания адреса${NC}"
    exit 1
fi

# Тест 2: Получение списка адресов
echo ""
echo -e "${YELLOW}[4/7] Получение списка адресов...${NC}"
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/addresses" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Ответ: $LIST_RESPONSE"

ADDRESS_COUNT=$(echo "$LIST_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin)))" 2>/dev/null || echo "0")

if [ "$ADDRESS_COUNT" -ge 1 ]; then
    echo -e "${GREEN}✓ Получено адресов: $ADDRESS_COUNT${NC}"
else
    echo -e "${RED}✗ Ошибка получения списка адресов${NC}"
    exit 1
fi

# Тест 3: Получение адреса по ID
echo ""
echo -e "${YELLOW}[5/7] Получение адреса по ID...${NC}"
GET_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/addresses/$ADDRESS_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Ответ: $GET_RESPONSE"

GET_CITY=$(echo "$GET_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('city', ''))" 2>/dev/null || echo "")

if [ "$GET_CITY" = "Москва" ]; then
    echo -e "${GREEN}✓ Адрес получен${NC}"
else
    echo -e "${RED}✗ Ошибка получения адреса${NC}"
    exit 1
fi

# Тест 4: Обновление адреса
echo ""
echo -e "${YELLOW}[6/7] Обновление адреса...${NC}"
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL$API_PREFIX/addresses/$ADDRESS_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "city": "Санкт-Петербург",
    "street": "Невский проспект"
  }')

echo "Ответ: $UPDATE_RESPONSE"

UPDATED_CITY=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('city', ''))" 2>/dev/null || echo "")

if [ "$UPDATED_CITY" = "Санкт-Петербург" ]; then
    echo -e "${GREEN}✓ Адрес обновлен${NC}"
else
    echo -e "${RED}✗ Ошибка обновления адреса${NC}"
    exit 1
fi

# Тест 5: Удаление адреса
echo ""
echo -e "${YELLOW}[7/7] Удаление адреса...${NC}"
DELETE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL$API_PREFIX/addresses/$ADDRESS_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$DELETE_STATUS" = "204" ]; then
    echo -e "${GREEN}✓ Адрес удален${NC}"
else
    echo -e "${RED}✗ Ошибка удаления адреса (код: $DELETE_STATUS)${NC}"
    exit 1
fi

# Проверка что адрес действительно удален
CHECK_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$BASE_URL$API_PREFIX/addresses/$ADDRESS_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$CHECK_RESPONSE" = "404" ]; then
    echo -e "${GREEN}✓ Адрес действительно удален (404)${NC}"
else
    echo -e "${RED}✗ Адрес не удален (код: $CHECK_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты управления адресами пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ Создание адреса (delivery)"
echo "  ✓ Получение списка адресов"
echo "  ✓ Получение адреса по ID"
echo "  ✓ Обновление адреса"
echo "  ✓ Удаление адреса"
echo ""
