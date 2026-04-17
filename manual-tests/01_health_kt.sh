#!/usr/bin/env bash
#
# Тестовый скрипт для проверки health-check endpoint Kotlin/Micronaut версии
# Задача 1: Инициализация проекта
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
echo "ShopEasy Kotlin - Health Check Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/3] Проверка доступности сервиса...${NC}"
if curl -s --connect-timeout $TIMEOUT "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Сервис доступен${NC}"
else
    echo -e "${RED}✗ Сервис недоступен. Запустите: cd app-kt && ./gradlew run${NC}"
    exit 1
fi

# Проверка health endpoint
echo ""
echo -e "${YELLOW}[2/3] Проверка health endpoint...${NC}"
RESPONSE=$(curl -s --connect-timeout $TIMEOUT "$BASE_URL/health")

echo "Ответ: $RESPONSE"

# Проверка структуры ответа
STATUS=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('data', {}).get('status', ''))" 2>/dev/null || echo "")
SERVICE=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('data', {}).get('service', ''))" 2>/dev/null || echo "")
DB=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('data', {}).get('db', ''))" 2>/dev/null || echo "")
SUCCESS=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('success', ''))" 2>/dev/null || echo "")

if [ "$STATUS" = "ok" ]; then
    echo -e "${GREEN}✓ Status: $STATUS${NC}"
else
    echo -e "${RED}✗ Status: $STATUS (ожидалось: ok)${NC}"
    exit 1
fi

if [ "$SERVICE" = "ShopEasy" ]; then
    echo -e "${GREEN}✓ Service: $SERVICE${NC}"
else
    echo -e "${RED}✗ Service: $SERVICE (ожидалось: ShopEasy)${NC}"
    exit 1
fi

if [ "$DB" = "connected" ] || [ "$DB" = "disconnected" ]; then
    echo -e "${GREEN}✓ Database: $DB${NC}"
else
    echo -e "${RED}✗ Database: $DB (ожидалось: connected/disconnected)${NC}"
    exit 1
fi

if [ "$SUCCESS" = "True" ] || [ "$SUCCESS" = "true" ]; then
    echo -e "${GREEN}✓ Success: $SUCCESS${NC}"
else
    echo -e "${RED}✗ Success: $SUCCESS (ожидалось: true)${NC}"
    exit 1
fi

# Проверка корневого endpoint
echo ""
echo -e "${YELLOW}[3/3] Проверка корневого endpoint...${NC}"
ROOT_RESPONSE=$(curl -s --connect-timeout $TIMEOUT "$BASE_URL/")
echo "Ответ: $ROOT_RESPONSE"

MESSAGE=$(echo "$ROOT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('message', ''))" 2>/dev/null || echo "")

if [ -n "$MESSAGE" ]; then
    echo -e "${GREEN}✓ Message: $MESSAGE${NC}"
else
    echo -e "${RED}✗ Не удалось получить сообщение${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты пройдены!${NC}"
echo "========================================"
echo ""
echo "Сервис работает корректно:"
echo "  - Health endpoint: $BASE_URL/health"
echo "  - API docs: $BASE_URL/swagger-ui"
echo "  - Database: $DB"
echo ""
