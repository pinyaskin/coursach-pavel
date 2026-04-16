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
BASE_URL="${BASE_URL:-http://localhost:8000}"
API_PREFIX="/api/v1"

echo "========================================"
echo "ShopEasy - Employee Login Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/4] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Тест 1: Вход сотрудника (admin)
echo ""
echo -e "${YELLOW}[2/4] Вход сотрудника (admin@shopeasy.ru)...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@shopeasy.ru",
    "password": "admin123"
  }')

echo "Ответ: $LOGIN_RESPONSE"

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")
ROLE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('role', ''))" 2>/dev/null || echo "")
USER_TYPE=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('user_type', ''))" 2>/dev/null || echo "")

if [ -n "$ACCESS_TOKEN" ] && [ "$ROLE" = "admin" ] && [ "$USER_TYPE" = "employee" ]; then
    echo -e "${GREEN}✓ Токен получен${NC}"
    echo "  Role: $ROLE"
    echo "  User type: $USER_TYPE"
else
    echo -e "${RED}✗ Не удалось получить токен или неверные данные${NC}"
    echo "  Role: $ROLE (ожидалось: admin)"
    echo "  User type: $USER_TYPE (ожидалось: employee)"
    exit 1
fi

# Тест 2: Получение информации о текущем пользователе
echo ""
echo -e "${YELLOW}[3/4] Получение информации о сотруднике...${NC}"
ME_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/auth/me" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Ответ: $ME_RESPONSE"

ME_EMAIL=$(echo "$ME_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('email', ''))" 2>/dev/null || echo "")
ME_USER_TYPE=$(echo "$ME_RESPONSE" | python3 -c "import sys, json; print('employee' if 'employee_id' in json.load(sys.stdin) else 'customer' if 'customer_id' in json.load(sys.stdin) else '')" 2>/dev/null || echo "")

if [ "$ME_EMAIL" = "admin@shopeasy.ru" ] && [ "$ME_USER_TYPE" = "employee" ]; then
    echo -e "${GREEN}✓ Информация о сотруднике получена${NC}"
else
    echo -e "${RED}✗ Не удалось получить информацию о сотруднике${NC}"
    echo "  Email: $ME_EMAIL (ожидалось: admin@shopeasy.ru)"
    echo "  User type: $ME_USER_TYPE (ожидалось: employee)"
    exit 1
fi

# Тест 3: Вход с неверным паролем
echo ""
echo -e "${YELLOW}[4/4] Проверка входа с неверным паролем...${NC}"
WRONG_PASSWORD_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@shopeasy.ru",
    "password": "wrongpassword"
  }')

if [ "$WRONG_PASSWORD_RESPONSE" = "401" ]; then
    echo -e "${GREEN}✓ Вход с неверным паролем отклонен (401 Unauthorized)${NC}"
else
    echo -e "${RED}✗ Вход с неверным паролем не отклонен (получен код: $WRONG_PASSWORD_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты аутентификации сотрудников пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ Вход сотрудника (admin@shopeasy.ru)"
echo "  ✓ Получение информации о сотруднике"
echo "  ✓ Отклонение входа с неверным паролем"
echo ""
echo "Access token (для тестов):"
echo "  $ACCESS_TOKEN"
echo ""
