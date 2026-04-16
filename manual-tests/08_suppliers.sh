#!/usr/bin/env bash
#
# Тестовый скрипт для проверки управления поставщиками
# Задача 8: Поставщики (CRUD)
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
echo "ShopEasy - Supplier Management Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/7] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Вход администратора
echo ""
echo -e "${YELLOW}[2/7] Вход администратора...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@shopeasy.ru",
    "password": "admin123"
  }')

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('access_token', ''))" 2>/dev/null || echo "")

if [ -z "$ACCESS_TOKEN" ]; then
    echo -e "${RED}✗ Не удалось войти как администратор${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Токен администратора получен${NC}"

# Тест 1: Получение списка поставщиков (пустой)
echo ""
echo -e "${YELLOW}[3/7] Получение списка поставщиков...${NC}"
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/suppliers" \
  -H "Authorization: Bearer $ACCESS_TOKEN")
echo "Ответ: $LIST_RESPONSE"
echo -e "${GREEN}✓ Список поставщиков получен${NC}"

# Тест 2: Создание поставщика
echo ""
echo -e "${YELLOW}[4/7] Создание поставщика...${NC}"
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/suppliers" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "name": "ООО Ромашка",
    "contact_info": "info@romashka.ru"
  }')

echo "Ответ: $CREATE_RESPONSE"

SUPPLIER_ID=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('supplier_id', ''))" 2>/dev/null || echo "")
SUPPLIER_NAME=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$SUPPLIER_ID" != "" ] && [ "$SUPPLIER_NAME" = "ООО Ромашка" ]; then
    echo -e "${GREEN}✓ Поставщик создан (ID: $SUPPLIER_ID)${NC}"
else
    echo -e "${RED}✗ Ошибка создания поставщика${NC}"
    exit 1
fi

# Тест 3: Получение поставщика по ID
echo ""
echo -e "${YELLOW}[5/7] Получение поставщика по ID...${NC}"
GET_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/suppliers/$SUPPLIER_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")
echo "Ответ: $GET_RESPONSE"

GET_NAME=$(echo "$GET_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$GET_NAME" = "ООО Ромашка" ]; then
    echo -e "${GREEN}✓ Поставщик получен${NC}"
else
    echo -e "${RED}✗ Ошибка получения поставщика${NC}"
    exit 1
fi

# Тест 4: Обновление поставщика
echo ""
echo -e "${YELLOW}[6/7] Обновление поставщика...${NC}"
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL$API_PREFIX/suppliers/$SUPPLIER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "name": "ООО Ромашка Плюс",
    "contact_info": "new@romashka.ru"
  }')

echo "Ответ: $UPDATE_RESPONSE"

UPDATED_NAME=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$UPDATED_NAME" = "ООО Ромашка Плюс" ]; then
    echo -e "${GREEN}✓ Поставщик обновлен${NC}"
else
    echo -e "${RED}✗ Ошибка обновления поставщика${NC}"
    exit 1
fi

# Тест 5: Удаление поставщика
echo ""
echo -e "${YELLOW}[7/7] Удаление поставщика...${NC}"
DELETE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL$API_PREFIX/suppliers/$SUPPLIER_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$DELETE_STATUS" = "204" ]; then
    echo -e "${GREEN}✓ Поставщик удален${NC}"
else
    echo -e "${RED}✗ Ошибка удаления поставщика (код: $DELETE_STATUS)${NC}"
    exit 1
fi

# Проверяем что поставщик действительно удален
CHECK_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$BASE_URL$API_PREFIX/suppliers/$SUPPLIER_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$CHECK_RESPONSE" = "404" ]; then
    echo -e "${GREEN}✓ Поставщик действительно удален (404)${NC}"
else
    echo -e "${RED}✗ Поставщик не удален (код: $CHECK_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты управления поставщиками пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ GET /suppliers — список (manager+)"
echo "  ✓ POST /suppliers — создать (manager+)"
echo "  ✓ GET /suppliers/{id} — детали (manager+)"
echo "  ✓ PUT /suppliers/{id} — обновить (manager+)"
echo "  ✓ DELETE /suppliers/{id} — удалить (admin)"
echo ""
