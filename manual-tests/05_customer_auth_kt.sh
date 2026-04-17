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
BASE_URL="${BASE_URL:-http://localhost:8001}"
TIMEOUT=10

echo "========================================"
echo "ShopEasy Kotlin - Customer Auth Test"
echo "========================================"
echo ""

# Проверка доступности сервиса
echo -e "${YELLOW}[1/6] Проверка доступности сервиса...${NC}"
if curl -s --connect-timeout $TIMEOUT "$BASE_URL/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Сервис доступен${NC}"
else
    echo -e "${RED}✗ Сервис недоступен. Запустите: cd app-kt && ./gradlew run${NC}"
    exit 1
fi

# Тест 1: Регистрация нового покупателя
echo ""
echo -e "${YELLOW}[2/6] Тест: Регистрация нового покупателя...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/customers/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@test.ru","password":"password123","full_name":"Test Customer","phone":"+79991234567"}')

echo "Ответ: $REGISTER_RESPONSE"

if echo "$REGISTER_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✓ Покупатель успешно зарегистрирован${NC}"
else
    # Может быть уже существует - это нормально для повторных запусков
    if echo "$REGISTER_RESPONSE" | grep -q "уже существует"; then
        echo -e "${YELLOW}⊘ Покупатель уже существует (продолжаем тесты)${NC}"
    else
        echo -e "${RED}✗ Ошибка регистрации${NC}"
        exit 1
    fi
fi

# Тест 2: Вход покупателя через общий login endpoint
echo ""
echo -e "${YELLOW}[3/6] Тест: Вход покупателя...${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@test.ru","password":"password123"}')

echo "Ответ: $LOGIN_RESPONSE"

if echo "$LOGIN_RESPONSE" | grep -q '"success":true'; then
    echo -e "${GREEN}✓ Покупатель успешно вошёл${NC}"
    CUSTOMER_TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    echo "Access token: ${CUSTOMER_TOKEN:0:50}..."
else
    echo -e "${RED}✗ Ошибка входа покупателя${NC}"
    exit 1
fi

# Тест 3: Получение профиля покупателя
echo ""
echo -e "${YELLOW}[4/6] Тест: Получение профиля покупателя (/customers/me)...${NC}"
if [ -n "$CUSTOMER_TOKEN" ]; then
    PROFILE_RESPONSE=$(curl -s -X GET "$BASE_URL/api/v1/customers/me" \
      -H "Authorization: Bearer $CUSTOMER_TOKEN")
    
    echo "Ответ: $PROFILE_RESPONSE"
    
    if echo "$PROFILE_RESPONSE" | grep -q '"email":"customer@test.ru"'; then
        echo -e "${GREEN}✓ Профиль покупателя получен${NC}"
    else
        echo -e "${RED}✗ Ошибка получения профиля${NC}"
    fi
else
    echo -e "${YELLOW}⊘ Пропущено (нет токена)${NC}"
fi

# Тест 4: Обновление профиля покупателя
echo ""
echo -e "${YELLOW}[5/6] Тест: Обновление профиля покупателя...${NC}"
if [ -n "$CUSTOMER_TOKEN" ]; then
    UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL/api/v1/customers/me" \
      -H "Authorization: Bearer $CUSTOMER_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"full_name":"Updated Customer Name","phone":"+79999999999"}')
    
    echo "Ответ: $UPDATE_RESPONSE"
    
    if echo "$UPDATE_RESPONSE" | grep -q '"success":true'; then
        echo -e "${GREEN}✓ Профиль успешно обновлён${NC}"
    else
        echo -e "${RED}✗ Ошибка обновления профиля${NC}"
    fi
else
    echo -e "${YELLOW}⊘ Пропущено (нет токена)${NC}"
fi

# Тест 5: Неправильный пароль
echo ""
echo -e "${YELLOW}[6/6] Тест: Неправильный пароль...${NC}"
WRONG_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@test.ru","password":"wrong_password"}')

echo "Ответ: $WRONG_RESPONSE"

if echo "$WRONG_RESPONSE" | grep -q '"success":false'; then
    echo -e "${GREEN}✓ Неправильный пароль отклонён (ошибка ожидаема)${NC}"
else
    echo -e "${RED}✗ Ошибка: неправильный пароль должен возвращать success:false${NC}"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Тесты аутентификации покупателей завершены!${NC}"
echo "========================================"
echo ""
echo "Тестовые данные:"
echo "  Email: customer@test.ru"
echo "  Пароль: password123"
echo ""
echo "API endpoints:"
echo "  POST /api/v1/customers/register - регистрация"
echo "  POST /api/v1/auth/login - вход"
echo "  GET  /api/v1/customers/me - профиль"
echo "  PUT  /api/v1/customers/me - обновление профиля"
echo ""
