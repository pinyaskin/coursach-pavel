#!/usr/bin/env bash
#
# Тестовый скрипт для проверки управления категориями
# Задача 7: Категории товаров (CRUD + иерархия)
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
echo "ShopEasy - Category Management Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/8] Проверка доступности сервиса...${NC}"
if ! curl -s --connect-timeout 5 "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${RED}✗ Сервис недоступен. Запустите: uvicorn app.main:app --reload${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Сервис доступен${NC}"

# Вход администратора
echo ""
echo -e "${YELLOW}[2/8] Вход администратора...${NC}"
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

# Тест 1: Получение списка категорий (пустой)
echo ""
echo -e "${YELLOW}[3/8] Получение списка категорий...${NC}"
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/categories")
echo "Ответ: $LIST_RESPONSE"
echo -e "${GREEN}✓ Список категорий получен${NC}"

# Тест 2: Создание категории
echo ""
echo -e "${YELLOW}[4/8] Создание категории...${NC}"
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/categories" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "name": "Электроника",
    "description": "Электронные устройства и аксессуары"
  }')

echo "Ответ: $CREATE_RESPONSE"

CATEGORY_ID=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('category_id', ''))" 2>/dev/null || echo "")
CATEGORY_NAME=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$CATEGORY_ID" != "" ] && [ "$CATEGORY_NAME" = "Электроника" ]; then
    echo -e "${GREEN}✓ Категория создана (ID: $CATEGORY_ID)${NC}"
else
    echo -e "${RED}✗ Ошибка создания категории${NC}"
    exit 1
fi

# Тест 3: Создание дочерней категории
echo ""
echo -e "${YELLOW}[5/8] Создание дочерней категории...${NC}"
CHILD_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/categories" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{
    \"name\": \"Смартфоны\",
    \"description\": \"Мобильные телефоны и смартфоны\",
    \"parent_category_id\": $CATEGORY_ID
  }")

echo "Ответ: $CHILD_RESPONSE"

CHILD_ID=$(echo "$CHILD_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('category_id', ''))" 2>/dev/null || echo "")
CHILD_PARENT=$(echo "$CHILD_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('parent_category_id', ''))" 2>/dev/null || echo "")

if [ "$CHILD_ID" != "" ] && [ "$CHILD_PARENT" = "$CATEGORY_ID" ]; then
    echo -e "${GREEN}✓ Дочерняя категория создана (ID: $CHILD_ID)${NC}"
else
    echo -e "${RED}✗ Ошибка создания дочерней категории${NC}"
    exit 1
fi

# Тест 4: Получение категории по ID
echo ""
echo -e "${YELLOW}[6/8] Получение категории по ID...${NC}"
GET_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/categories/$CATEGORY_ID")
echo "Ответ: $GET_RESPONSE"

GET_NAME=$(echo "$GET_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$GET_NAME" = "Электроника" ]; then
    echo -e "${GREEN}✓ Категория получена${NC}"
else
    echo -e "${RED}✗ Ошибка получения категории${NC}"
    exit 1
fi

# Тест 5: Обновление категории
echo ""
echo -e "${YELLOW}[7/8] Обновление категории...${NC}"
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL$API_PREFIX/categories/$CATEGORY_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "name": "Электроника и гаджеты",
    "description": "Обновленное описание"
  }')

echo "Ответ: $UPDATE_RESPONSE"

UPDATED_NAME=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$UPDATED_NAME" = "Электроника и гаджеты" ]; then
    echo -e "${GREEN}✓ Категория обновлена${NC}"
else
    echo -e "${RED}✗ Ошибка обновления категории${NC}"
    exit 1
fi

# Тест 6: Попытка удалить категорию с дочерними (должна быть ошибка)
echo ""
echo -e "${YELLOW}[8/8] Попытка удаления категории с дочерними...${NC}"
DELETE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL$API_PREFIX/categories/$CATEGORY_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$DELETE_STATUS" = "400" ]; then
    echo -e "${GREEN}✓ Удаление заблокировано (400 Bad Request)${NC}"
else
    echo -e "${RED}✗ Удаление прошло успешно или другая ошибка (код: $DELETE_STATUS)${NC}"
    exit 1
fi

# Удаляем дочернюю категорию
echo ""
echo -e "${YELLOW}Удаление дочерней категории...${NC}"
curl -s -X DELETE "$BASE_URL$API_PREFIX/categories/$CHILD_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN" > /dev/null
echo -e "${GREEN}✓ Дочерняя категория удалена${NC}"

# Теперь удаляем родительскую
echo ""
echo -e "${YELLOW}Удаление родительской категории...${NC}"
DELETE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL$API_PREFIX/categories/$CATEGORY_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$DELETE_STATUS" = "204" ]; then
    echo -e "${GREEN}✓ Категория удалена${NC}"
else
    echo -e "${RED}✗ Ошибка удаления категории (код: $DELETE_STATUS)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты управления категориями пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ Получение списка категорий"
echo "  ✓ Создание категории"
echo "  ✓ Создание дочерней категории (иерархия)"
echo "  ✓ Получение категории по ID"
echo "  ✓ Обновление категории"
echo "  ✓ Защита от удаления категории с дочерними"
echo "  ✓ Удаление категории"
echo ""
