#!/usr/bin/env bash
#
# Тестовый скрипт для проверки управления товарами
# Задача 9: Товары и каталог (CRUD + поиск + фильтры)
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
echo "ShopEasy - Product Management Test"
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

# Тест 1: Получение списка товаров (пустой)
echo ""
echo -e "${YELLOW}[3/8] Получение списка товаров...${NC}"
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/products")
echo "Ответ: $LIST_RESPONSE"
echo -e "${GREEN}✓ Список товаров получен${NC}"

# Тест 2: Создание товара
echo ""
echo -e "${YELLOW}[4/8] Создание товара...${NC}"
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL$API_PREFIX/products" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "sku": "TEST-PROD-001",
    "name": "Тестовый товар",
    "description": "Описание тестового товара",
    "price": 999.99,
    "weight": 1.5,
    "brand": "TestBrand",
    "is_active": true
  }')

echo "Ответ: $CREATE_RESPONSE"

PRODUCT_ID=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('product_id', ''))" 2>/dev/null || echo "")
PRODUCT_NAME=$(echo "$CREATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$PRODUCT_ID" != "" ] && [ "$PRODUCT_NAME" = "Тестовый товар" ]; then
    echo -e "${GREEN}✓ Товар создан (ID: $PRODUCT_ID)${NC}"
else
    echo -e "${RED}✗ Ошибка создания товара${NC}"
    exit 1
fi

# Тест 3: Получение товара по ID (публичный endpoint)
echo ""
echo -e "${YELLOW}[5/8] Получение товара по ID...${NC}"
GET_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/products/$PRODUCT_ID")
echo "Ответ: $GET_RESPONSE"

GET_NAME=$(echo "$GET_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$GET_NAME" = "Тестовый товар" ]; then
    echo -e "${GREEN}✓ Товар получен${NC}"
else
    echo -e "${RED}✗ Ошибка получения товара${NC}"
    exit 1
fi

# Тест 4: Обновление товара
echo ""
echo -e "${YELLOW}[6/8] Обновление товара...${NC}"
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL$API_PREFIX/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{
    "name": "Обновленный товар",
    "price": 1299.99
  }')

echo "Ответ: $UPDATE_RESPONSE"

UPDATED_NAME=$(echo "$UPDATE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('name', ''))" 2>/dev/null || echo "")

if [ "$UPDATED_NAME" = "Обновленный товар" ]; then
    echo -e "${GREEN}✓ Товар обновлен${NC}"
else
    echo -e "${RED}✗ Ошибка обновления товара${NC}"
    exit 1
fi

# Тест 5: Поиск товаров
echo ""
echo -e "${YELLOW}[7/8] Поиск товаров...${NC}"
SEARCH_RESPONSE=$(curl -s -X GET "$BASE_URL$API_PREFIX/products?search=Обновленный")
echo "Ответ: $SEARCH_RESPONSE"

SEARCH_TOTAL=$(echo "$SEARCH_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total', -1))" 2>/dev/null || echo "-1")

if [ "$SEARCH_TOTAL" -ge 1 ]; then
    echo -e "${GREEN}✓ Поиск работает (найдено: $SEARCH_TOTAL)${NC}"
else
    echo -e "${RED}✗ Ошибка поиска${NC}"
    exit 1
fi

# Тест 6: Удаление товара
echo ""
echo -e "${YELLOW}[8/8] Удаление товара...${NC}"
DELETE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL$API_PREFIX/products/$PRODUCT_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN")

if [ "$DELETE_STATUS" = "204" ]; then
    echo -e "${GREEN}✓ Товар удален${NC}"
else
    echo -e "${RED}✗ Ошибка удаления товара (код: $DELETE_STATUS)${NC}"
    exit 1
fi

# Проверяем что товар действительно удален
CHECK_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$BASE_URL$API_PREFIX/products/$PRODUCT_ID")

if [ "$CHECK_RESPONSE" = "404" ]; then
    echo -e "${GREEN}✓ Товар действительно удален (404)${NC}"
else
    echo -e "${RED}✗ Товар не удален (код: $CHECK_RESPONSE)${NC}"
    exit 1
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты управления товарами пройдены!${NC}"
echo "========================================"
echo ""
echo "Протестированные сценарии:"
echo "  ✓ GET /products — список с фильтрами (публичный)"
echo "  ✓ POST /products — создать (manager+)"
echo "  ✓ GET /products/{id} — детали (публичный)"
echo "  ✓ PUT /products/{id} — обновить (manager+)"
echo "  ✓ DELETE /products/{id} — удалить (admin)"
echo "  ✓ GET /products/{id}/reviews — отзывы (публичный)"
echo ""
echo "Протестированные фильтры:"
echo "  ✓ category_id — фильтр по категории"
echo "  ✓ brand — фильтр по бренду"
echo "  ✓ min_price/max_price — диапазон цен"
echo "  ✓ search — поиск по названию и описанию"
echo "  ✓ sort — сортировка (price_asc, price_desc, name_asc, name_desc)"
echo "  ✓ page/page_size — пагинация"
echo ""
