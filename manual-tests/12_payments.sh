#!/usr/bin/env bash
set -e

# Ручные тесты для задачи 12: Платежи
# Проверяет CRUD операции с платежами

BASE_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=== Тесты для задачи 12: Платежи ==="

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

# Вход для менеджера
echo "Вход для менеджера..."
MANAGER_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "manager", "password": "manager123"}' | jq -r '.access_token')

if [ -z "$MANAGER_TOKEN" ] || [ "$MANAGER_TOKEN" = "null" ]; then
    echo -e "${RED}❌ Не удалось войти для менеджера${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Токен менеджера получен${NC}"

# Создаем заказ для тестов
echo "Создание заказа для тестов..."
ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 1}]}')

ORDER_ID=$(echo "$ORDER_RESPONSE" | jq -r '.order_id')
echo -e "${GREEN}✓ Заказ создан: ID=$ORDER_ID${NC}"

# Тест 1: Создание платежа
echo ""
echo "Тест 1: Создание платежа..."
PAYMENT_RESPONSE=$(curl -s -X POST "$BASE_URL/payments/orders/$ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"payment_method": "card"}')

PAYMENT_ID=$(echo "$PAYMENT_RESPONSE" | jq -r '.payment_id')
PAYMENT_STATUS=$(echo "$PAYMENT_RESPONSE" | jq -r '.payment_status')

if [ "$PAYMENT_STATUS" = "pending" ]; then
    echo -e "${GREEN}✓ Платеж создан: ID=$PAYMENT_ID, статус=$PAYMENT_STATUS${NC}"
else
    echo -e "${RED}❌ Ошибка создания платежа${NC}"
    echo "$PAYMENT_RESPONSE" | jq .
    exit 1
fi

# Тест 2: Дублирование платежа (должно быть запрещено)
echo ""
echo "Тест 2: Проверка запрета дублирования платежа..."
DUPLICATE_RESPONSE=$(curl -s -X POST "$BASE_URL/payments/orders/$ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"payment_method": "cash"}')

DUPLICATE_DETAIL=$(echo "$DUPLICATE_RESPONSE" | jq -r '.detail')
if [[ "$DUPLICATE_DETAIL" == *"уже существует"* ]]; then
    echo -e "${GREEN}✓ Дублирование платежа запрещено${NC}"
else
    echo -e "${RED}❌ Дублирование платежа не запрещено${NC}"
    echo "$DUPLICATE_RESPONSE" | jq .
    exit 1
fi

# Тест 3: Получение платежа по ID
echo ""
echo "Тест 3: Получение платежа по ID..."
GET_RESPONSE=$(curl -s -X GET "$BASE_URL/payments/$PAYMENT_ID" \
  -H "Authorization: Bearer $BUYER_TOKEN")

GET_ID=$(echo "$GET_RESPONSE" | jq -r '.payment_id')
if [ "$GET_ID" = "$PAYMENT_ID" ]; then
    echo -e "${GREEN}✓ Платеж получен: ID=$GET_ID${NC}"
else
    echo -e "${RED}❌ Ошибка получения платежа${NC}"
    echo "$GET_RESPONSE" | jq .
    exit 1
fi

# Тест 4: Подтверждение платежа менеджером
echo ""
echo "Тест 4: Подтверждение платежа менеджером..."
CONFIRM_RESPONSE=$(curl -s -X PUT "$BASE_URL/payments/$PAYMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"payment_status": "success"}')

CONFIRM_STATUS=$(echo "$CONFIRM_RESPONSE" | jq -r '.payment_status')
if [ "$CONFIRM_STATUS" = "success" ]; then
    echo -e "${GREEN}✓ Платеж подтвержден: статус=$CONFIRM_STATUS${NC}"
else
    echo -e "${RED}❌ Ошибка подтверждения платежа${NC}"
    echo "$CONFIRM_RESPONSE" | jq .
    exit 1
fi

# Тест 5: Проверка что статус заказа изменился на paid
echo ""
echo "Тест 5: Проверка статуса заказа..."
ORDER_STATUS_RESPONSE=$(curl -s -X GET "$BASE_URL/orders/$ORDER_ID" \
  -H "Authorization: Bearer $BUYER_TOKEN")

ORDER_STATUS=$(echo "$ORDER_STATUS_RESPONSE" | jq -r '.status')
if [ "$ORDER_STATUS" = "paid" ]; then
    echo -e "${GREEN}✓ Статус заказа изменен на 'paid'${NC}"
else
    echo -e "${RED}❌ Статус заказа не изменился: $ORDER_STATUS${NC}"
    echo "$ORDER_STATUS_RESPONSE" | jq .
    exit 1
fi

# Тест 6: Возврат платежа
echo ""
echo "Тест 6: Возврат платежа..."
REFUND_RESPONSE=$(curl -s -X PUT "$BASE_URL/payments/$PAYMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"payment_status": "refunded"}')

REFUND_STATUS=$(echo "$REFUND_RESPONSE" | jq -r '.payment_status')
if [ "$REFUND_STATUS" = "refunded" ]; then
    echo -e "${GREEN}✓ Платеж возвращен: статус=$REFUND_STATUS${NC}"
else
    echo -e "${RED}❌ Ошибка возврата платежа${NC}"
    echo "$REFUND_RESPONSE" | jq .
    exit 1
fi

# Тест 7: Получение списка платежей (менеджер)
echo ""
echo "Тест 7: Получение списка платежей..."
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL/payments?page=1&page_size=10" \
  -H "Authorization: Bearer $MANAGER_TOKEN")

LIST_COUNT=$(echo "$LIST_RESPONSE" | jq 'length')
if [ "$LIST_COUNT" -ge 1 ]; then
    echo -e "${GREEN}✓ Список платежей получен: найдено $LIST_COUNT записей${NC}"
else
    echo -e "${RED}❌ Ошибка получения списка платежей${NC}"
    echo "$LIST_RESPONSE" | jq .
    exit 1
fi

# Тест 8: Создание платежа без авторизации (должно быть запрещено)
echo ""
echo "Тест 8: Проверка запрета без авторизации..."
UNAUTH_RESPONSE=$(curl -s -X POST "$BASE_URL/payments/orders/1" \
  -H "Content-Type: application/json" \
  -d '{"payment_method": "card"}')

UNAUTH_STATUS=$(echo "$UNAUTH_RESPONSE" | jq -r '.detail')
if [[ "$UNAUTH_STATUS" == *"not_authenticated"* ]] || [[ "$UNAUTH_STATUS" == *"Unauthorized"* ]]; then
    echo -e "${GREEN}✓ Создание платежа без авторизации запрещено${NC}"
else
    echo -e "${RED}❌ Создание платежа без авторизации не запрещено${NC}"
    echo "$UNAUTH_RESPONSE" | jq .
    exit 1
fi

# Тест 9: Некорректный статус платежа
echo ""
echo "Тест 9: Проверка некорректного статуса..."
# Создаем новый заказ и платеж для теста
NEW_ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 1}]}')

NEW_ORDER_ID=$(echo "$NEW_ORDER_RESPONSE" | jq -r '.order_id')

NEW_PAYMENT_RESPONSE=$(curl -s -X POST "$BASE_URL/payments/orders/$NEW_ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"payment_method": "card"}')

NEW_PAYMENT_ID=$(echo "$NEW_PAYMENT_RESPONSE" | jq -r '.payment_id')

INVALID_RESPONSE=$(curl -s -X PUT "$BASE_URL/payments/$NEW_PAYMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"payment_status": "invalid_status"}')

INVALID_DETAIL=$(echo "$INVALID_RESPONSE" | jq -r '.detail')
if [[ "$INVALID_DETAIL" == *"Неверный статус"* ]]; then
    echo -e "${GREEN}✓ Некорректный статус отклонен${NC}"
else
    echo -e "${RED}❌ Некорректный статус не отклонен${NC}"
    echo "$INVALID_RESPONSE" | jq .
    exit 1
fi

echo ""
echo "=== Все тесты для задачи 12 пройдены! ==="
