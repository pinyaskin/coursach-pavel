#!/usr/bin/env bash
set -e

# Ручные тесты для задачи 13: Отгрузки
# Проверяет CRUD операции с отгрузками

BASE_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=== Тесты для задачи 13: Отгрузки ==="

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

# Создаем заказ для тестов
echo "Создание заказа для тестов..."
ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 1}]}')

ORDER_ID=$(echo "$ORDER_RESPONSE" | jq -r '.order_id')
echo -e "${GREEN}✓ Заказ создан: ID=$ORDER_ID${NC}"

# Тест 1: Создание отгрузки
echo ""
echo "Тест 1: Создание отгрузки..."
SHIPMENT_RESPONSE=$(curl -s -X POST "$BASE_URL/shipments/orders/$ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{
    "carrier": "DHL Express",
    "tracking_number": "SHIP123456789",
    "estimated_delivery": "2025-05-01T12:00:00"
  }')

SHIPMENT_ID=$(echo "$SHIPMENT_RESPONSE" | jq -r '.shipment_id')
SHIPMENT_STATUS=$(echo "$SHIPMENT_RESPONSE" | jq -r '.status')

if [ "$SHIPMENT_STATUS" = "pending" ]; then
    echo -e "${GREEN}✓ Отгрузка создана: ID=$SHIPMENT_ID, статус=$SHIPMENT_STATUS${NC}"
else
    echo -e "${RED}❌ Ошибка создания отгрузки${NC}"
    echo "$SHIPMENT_RESPONSE" | jq .
    exit 1
fi

# Тест 2: Дублирование отгрузки (должно быть запрещено)
echo ""
echo "Тест 2: Проверка запрета дублирования отгрузки..."
DUPLICATE_RESPONSE=$(curl -s -X POST "$BASE_URL/shipments/orders/$ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"carrier": "FedEx"}')

DUPLICATE_DETAIL=$(echo "$DUPLICATE_RESPONSE" | jq -r '.detail')
if [[ "$DUPLICATE_DETAIL" == *"уже существует"* ]]; then
    echo -e "${GREEN}✓ Дублирование отгрузки запрещено${NC}"
else
    echo -e "${RED}❌ Дублирование отгрузки не запрещено${NC}"
    echo "$DUPLICATE_RESPONSE" | jq .
    exit 1
fi

# Тест 3: Получение отгрузки по ID
echo ""
echo "Тест 3: Получение отгрузки по ID..."
GET_RESPONSE=$(curl -s -X GET "$BASE_URL/shipments/$SHIPMENT_ID" \
  -H "Authorization: Bearer $MANAGER_TOKEN")

GET_ID=$(echo "$GET_RESPONSE" | jq -r '.shipment_id')
if [ "$GET_ID" = "$SHIPMENT_ID" ]; then
    echo -e "${GREEN}✓ Отгрузка получена: ID=$GET_ID${NC}"
else
    echo -e "${RED}❌ Ошибка получения отгрузки${NC}"
    echo "$GET_RESPONSE" | jq .
    exit 1
fi

# Тест 4: Обновление отгрузки
echo ""
echo "Тест 4: Обновление отгрузки..."
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL/shipments/$SHIPMENT_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{
    "carrier": "FedEx",
    "tracking_number": "NEW987654321"
  }')

UPDATE_CARRIER=$(echo "$UPDATE_RESPONSE" | jq -r '.carrier')
UPDATE_TRACKING=$(echo "$UPDATE_RESPONSE" | jq -r '.tracking_number')
if [ "$UPDATE_CARRIER" = "FedEx" ] && [ "$UPDATE_TRACKING" = "NEW987654321" ]; then
    echo -e "${GREEN}✓ Отгрузка обновлена: carrier=$UPDATE_CARRIER, tracking=$UPDATE_TRACKING${NC}"
else
    echo -e "${RED}❌ Ошибка обновления отгрузки${NC}"
    echo "$UPDATE_RESPONSE" | jq .
    exit 1
fi

# Тест 5: Обновление статуса отгрузки
echo ""
echo "Тест 5: Обновление статуса отгрузки..."
STATUS_RESPONSE=$(curl -s -X PUT "$BASE_URL/shipments/$SHIPMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"status": "shipped"}')

NEW_STATUS=$(echo "$STATUS_RESPONSE" | jq -r '.status')
if [ "$NEW_STATUS" = "shipped" ]; then
    echo -e "${GREEN}✓ Статус отгрузки обновлен: $NEW_STATUS${NC}"
else
    echo -e "${RED}❌ Ошибка обновления статуса отгрузки${NC}"
    echo "$STATUS_RESPONSE" | jq .
    exit 1
fi

# Тест 6: Обновление статуса до delivered
echo ""
echo "Тест 6: Обновление статуса до delivered..."
DELIVERED_RESPONSE=$(curl -s -X PUT "$BASE_URL/shipments/$SHIPMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"status": "delivered"}')

DELIVERED_STATUS=$(echo "$DELIVERED_RESPONSE" | jq -r '.status')
ACTUAL_DELIVERY=$(echo "$DELIVERED_RESPONSE" | jq -r '.actual_delivery')
if [ "$DELIVERED_STATUS" = "delivered" ] && [ "$ACTUAL_DELIVERY" != "null" ]; then
    echo -e "${GREEN}✓ Отгрузка доставлена: статус=$DELIVERED_STATUS, дата=$ACTUAL_DELIVERY${NC}"
else
    echo -e "${RED}❌ Ошибка обновления статуса до delivered${NC}"
    echo "$DELIVERED_RESPONSE" | jq .
    exit 1
fi

# Тест 7: Получение списка отгрузок
echo ""
echo "Тест 7: Получение списка отгрузок..."
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL/shipments?page=1&page_size=10" \
  -H "Authorization: Bearer $MANAGER_TOKEN")

LIST_COUNT=$(echo "$LIST_RESPONSE" | jq 'length')
if [ "$LIST_COUNT" -ge 1 ]; then
    echo -e "${GREEN}✓ Список отгрузок получен: найдено $LIST_COUNT записей${NC}"
else
    echo -e "${RED}❌ Ошибка получения списка отгрузок${NC}"
    echo "$LIST_RESPONSE" | jq .
    exit 1
fi

# Тест 8: Создание отгрузки без авторизации (должно быть запрещено)
echo ""
echo "Тест 8: Проверка запрета без авторизации..."
UNAUTH_RESPONSE=$(curl -s -X POST "$BASE_URL/shipments/orders/1" \
  -H "Content-Type: application/json" \
  -d '{"carrier": "DHL"}')

UNAUTH_STATUS=$(echo "$UNAUTH_RESPONSE" | jq -r '.detail')
if [[ "$UNAUTH_STATUS" == *"not_authenticated"* ]] || [[ "$UNAUTH_STATUS" == *"Unauthorized"* ]]; then
    echo -e "${GREEN}✓ Создание отгрузки без авторизации запрещено${NC}"
else
    echo -e "${RED}❌ Создание отгрузки без авторизации не запрещено${NC}"
    echo "$UNAUTH_RESPONSE" | jq .
    exit 1
fi

# Тест 9: Некорректный статус отгрузки
echo ""
echo "Тест 9: Проверка некорректного статуса..."
# Создаем новый заказ и отгрузку для теста
NEW_ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BUYER_TOKEN" \
  -d '{"items": [{"product_id": 1, "quantity": 1}]}')

NEW_ORDER_ID=$(echo "$NEW_ORDER_RESPONSE" | jq -r '.order_id')

NEW_SHIPMENT_RESPONSE=$(curl -s -X POST "$BASE_URL/shipments/orders/$NEW_ORDER_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"carrier": "DHL"}')

NEW_SHIPMENT_ID=$(echo "$NEW_SHIPMENT_RESPONSE" | jq -r '.shipment_id')

INVALID_RESPONSE=$(curl -s -X PUT "$BASE_URL/shipments/$NEW_SHIPMENT_ID/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MANAGER_TOKEN" \
  -d '{"status": "invalid_status"}')

INVALID_DETAIL=$(echo "$INVALID_RESPONSE" | jq -r '.detail')
if [[ "$INVALID_DETAIL" == *"Неверный статус"* ]]; then
    echo -e "${GREEN}✓ Некорректный статус отклонен${NC}"
else
    echo -e "${RED}❌ Некорректный статус не отклонен${NC}"
    echo "$INVALID_RESPONSE" | jq .
    exit 1
fi

echo ""
echo "=== Все тесты для задачи 13 пройдены! ==="
