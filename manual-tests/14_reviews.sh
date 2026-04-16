#!/usr/bin/env bash
set -e

# Ручные тесты для задачи 14: Отзывы и рейтинги
# Проверяет CRUD операции с отзывами

BASE_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=== Тесты для задачи 14: Отзывы и рейтинги ==="

# Вход для менеджера
echo "Вход для менеджера..."
MANAGER_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "manager@shopeasy.ru", "password": "manager123"}' | jq -r '.access_token')

if [ -z "$MANAGER_TOKEN" ] || [ "$MANAGER_TOKEN" = "null" ]; then
    echo -e "${RED}❌ Не удалось войти для менеджера${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Токен менеджера получен${NC}"

# Вход для покупателя
echo "Вход для покупателя..."
BUYER_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "buyer@test.ru", "password": "pass123"}' | jq -r '.access_token')

if [ -z "$BUYER_TOKEN" ] || [ "$BUYER_TOKEN" = "null" ]; then
    echo -e "${RED}❌ Не удалось войти для покупателя${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Токен покупателя получен${NC}"

# Тест 1: Создание отзыва (требуется покупка)
echo ""
echo "Тест 1: Создание отзыва..."

# Сначала создадим заказ
ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 1}]}')

ORDER_ID=$(echo "$ORDER_RESPONSE" | jq -r '.order_id')
PRODUCT_ID=1

REVIEW_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{
    "rating": 5,
    "review_text": "Отличный товар! Очень доволен покупкой."
  }')

REVIEW_ID=$(echo "$REVIEW_RESPONSE" | jq -r '.review_id')
REVIEW_RATING=$(echo "$REVIEW_RESPONSE" | jq -r '.rating')

if [ "$REVIEW_RATING" = "5" ]; then
    echo -e "${GREEN}✓ Отзыв создан: ID=$REVIEW_ID, рейтинг=$REVIEW_RATING${NC}"
else
    echo -e "${RED}❌ Ошибка создания отзыва${NC}"
    echo "$REVIEW_RESPONSE" | jq .
    exit 1
fi

# Тест 2: Дублирование отзыва (должно быть запрещено)
echo ""
echo "Тест 2: Проверка запрета дублирования отзыва..."
DUPLICATE_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 4, "review_text": "Еще раз"}')

DUPLICATE_DETAIL=$(echo "$DUPLICATE_RESPONSE" | jq -r '.detail')
if [[ "$DUPLICATE_DETAIL" == *"уже оставляли"* ]]; then
    echo -e "${GREEN}✓ Дублирование отзыва запрещено${NC}"
else
    echo -e "${RED}❌ Дублирование отзыва не запрещено${NC}"
    echo "$DUPLICATE_RESPONSE" | jq .
    exit 1
fi

# Тест 3: Отзыв без покупки (должно быть запрещено)
echo ""
echo "Тест 3: Проверка запрета отзыва без покупки..."
# Создаем новый товар и пытаемся оставить отзыв без покупки
NEW_PRODUCT_RESPONSE=$(curl -s -X POST "$BASE_URL/products" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{
    "sku": "REVIEW_TEST",
    "name": "Товар для теста отзыва",
    "price": "99.99"
  }')

NEW_PRODUCT_ID=$(echo "$NEW_PRODUCT_RESPONSE" | jq -r '.product_id')

NO_PURCHASE_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$NEW_PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 5, "review_text": "Без покупки"}')

NO_PURCHASE_STATUS=$(echo "$NO_PURCHASE_RESPONSE" | jq -r '.detail')
if [[ "$NO_PURCHASE_STATUS" == *"покупавшие"* ]]; then
    echo -e "${GREEN}✓ Отзыв без покупки запрещен${NC}"
else
    echo -e "${RED}❌ Отзыв без покупки не запрещен${NC}"
    echo "$NO_PURCHASE_RESPONSE" | jq .
    exit 1
fi

# Тест 4: Получение отзыва по ID (публичный)
echo ""
echo "Тест 4: Получение отзыва по ID..."
GET_RESPONSE=$(curl -s -X GET "$BASE_URL/reviews/$REVIEW_ID")

GET_ID=$(echo "$GET_RESPONSE" | jq -r '.review_id')
if [ "$GET_ID" = "$REVIEW_ID" ]; then
    echo -e "${GREEN}✓ Отзыв получен: ID=$GET_ID${NC}"
else
    echo -e "${RED}❌ Ошибка получения отзыва${NC}"
    echo "$GET_RESPONSE" | jq .
    exit 1
fi

# Тест 5: Обновление отзыва автором
echo ""
echo "Тест 5: Обновление отзыва автором..."
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL/reviews/$REVIEW_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{
    "rating": 4,
    "review_text": "Обновленный текст отзыва"
  }')

UPDATE_RATING=$(echo "$UPDATE_RESPONSE" | jq -r '.rating')
UPDATE_TEXT=$(echo "$UPDATE_RESPONSE" | jq -r '.review_text')
if [ "$UPDATE_RATING" = "4" ] && [ "$UPDATE_TEXT" = "Обновленный текст отзыва" ]; then
    echo -e "${GREEN}✓ Отзыв обновлен: рейтинг=$UPDATE_RATING${NC}"
else
    echo -e "${RED}❌ Ошибка обновления отзыва${NC}"
    echo "$UPDATE_RESPONSE" | jq .
    exit 1
fi

# Тест 6: Получение списка отзывов (публичный)
echo ""
echo "Тест 6: Получение списка отзывов..."
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL/reviews?product_id=$PRODUCT_ID")

LIST_COUNT=$(echo "$LIST_RESPONSE" | jq 'length')
if [ "$LIST_COUNT" -ge 1 ]; then
    echo -e "${GREEN}✓ Список отзывов получен: найдено $LIST_COUNT записей${NC}"
else
    echo -e "${RED}❌ Ошибка получения списка отзывов${NC}"
    echo "$LIST_RESPONSE" | jq .
    exit 1
fi

# Тест 7: Обновление отзыва менеджером
echo ""
echo "Тест 7: Обновление отзыва менеджером..."
MANAGER_UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL/reviews/$REVIEW_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"rating": 5}')

MANAGER_UPDATE_RATING=$(echo "$MANAGER_UPDATE_RESPONSE" | jq -r '.rating')
if [ "$MANAGER_UPDATE_RATING" = "5" ]; then
    echo -e "${GREEN}✓ Отзыв обновлен менеджером: рейтинг=$MANAGER_UPDATE_RATING${NC}"
else
    echo -e "${RED}❌ Ошибка обновления отзыва менеджером${NC}"
    echo "$MANAGER_UPDATE_RESPONSE" | jq .
    exit 1
fi

# Тест 8: Удаление отзыва автором
echo ""
echo "Тест 8: Создание и удаление отзыва автором..."
# Создаем новый отзыв для удаления
NEW_REVIEW_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 3, "review_text": "Удалить"}')

NEW_REVIEW_ID=$(echo "$NEW_REVIEW_RESPONSE" | jq -r '.review_id')

# Удаляем отзыв
DELETE_RESPONSE=$(curl -s -X DELETE "$BASE_URL/reviews/$NEW_REVIEW_ID" \
  -H "Authorization: Bearer $BUYER_TOKEN")

# Проверяем что отзыв удален
CHECK_DELETED=$(curl -s -X GET "$BASE_URL/reviews/$NEW_REVIEW_ID")
CHECK_STATUS=$(echo "$CHECK_DELETED" | jq -r '.detail')
if [[ "$CHECK_STATUS" == *"не найден"* ]]; then
    echo -e "${GREEN}✓ Отзыв удален автором${NC}"
else
    echo -e "${RED}❌ Ошибка удаления отзыва${NC}"
    echo "$CHECK_DELETED" | jq .
    exit 1
fi

# Тест 9: Удаление отзыва менеджером
echo ""
echo "Тест 9: Создание и удаление отзыва менеджером..."
# Создаем новый отзыв для удаления
NEW_REVIEW2_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 2, "review_text": "Удалить менеджером"}')

NEW_REVIEW2_ID=$(echo "$NEW_REVIEW2_RESPONSE" | jq -r '.review_id')

# Удаляем отзыв менеджером
curl -s -X DELETE "$BASE_URL/reviews/$NEW_REVIEW2_ID" \
  -H "Authorization: Bearer $MANAGER_TOKEN" > /dev/null

# Проверяем что отзыв удален
CHECK_DELETED2=$(curl -s -X GET "$BASE_URL/reviews/$NEW_REVIEW2_ID")
CHECK_STATUS2=$(echo "$CHECK_DELETED2" | jq -r '.detail')
if [[ "$CHECK_STATUS2" == *"не найден"* ]]; then
    echo -e "${GREEN}✓ Отзыв удален менеджером${NC}"
else
    echo -e "${RED}❌ Ошибка удаления отзыва менеджером${NC}"
    exit 1
fi

# Тест 10: Некорректный рейтинг
echo ""
echo "Тест 10: Проверка некорректного рейтинга..."
INVALID_RESPONSE=$(curl -s -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 10, "review_text": "Некорректно"}')

# Должно вернуть 422 (validation error)
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/reviews/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"rating": 10, "review_text": "Некорректно"}')

if [ "$HTTP_CODE" = "422" ]; then
    echo -e "${GREEN}✓ Некорректный рейтинг отклонен (HTTP $HTTP_CODE)${NC}"
else
    echo -e "${RED}❌ Некорректный рейтинг не отклонен${NC}"
    exit 1
fi

echo ""
echo "=== Все тесты для задачи 14 пройдены! ==="
