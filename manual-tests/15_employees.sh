#!/usr/bin/env bash
set -e

# Ручные тесты для задачи 15: Сотрудники (админка)
# Проверяет CRUD операции с сотрудниками

BASE_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=== Тесты для задачи 15: Сотрудники (админка) ==="

# Вход для администратора
echo "Вход для администратора..."
ADMIN_TOKEN=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@shopeasy.ru", "password": "admin123"}' | jq -r '.access_token')

if [ -z "$ADMIN_TOKEN" ] || [ "$ADMIN_TOKEN" = "null" ]; then
    echo -e "${RED}❌ Не удалось войти для администратора${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Токен администратора получен${NC}"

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

# Тест 1: Получение списка сотрудников
echo ""
echo "Тест 1: Получение списка сотрудников..."
LIST_RESPONSE=$(curl -s -X GET "$BASE_URL/employees?page=1&page_size=10" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

# Проверяем что это массив
if echo "$LIST_RESPONSE" | jq -e 'type == "array"' > /dev/null; then
    LIST_COUNT=$(echo "$LIST_RESPONSE" | jq 'length')
    echo -e "${GREEN}✓ Список сотрудников получен: найдено $LIST_COUNT записей${NC}"
else
    echo -e "${RED}❌ Ошибка получения списка сотрудников${NC}"
    echo "$LIST_RESPONSE" | jq .
    exit 1
fi

# Тест 2: Создание сотрудника
echo ""
echo "Тест 2: Создание сотрудника..."
CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL/employees" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "full_name": "Иванов Иван Иванович",
    "role": "manager",
    "email": "ivanov@shopeasy.ru",
    "phone": "+79991234567",
    "department": "Отдел продаж",
    "hire_date": "2024-01-15"
  }')

EMPLOYEE_ID=$(echo "$CREATE_RESPONSE" | jq -r '.employee_id')
EMPLOYEE_NAME=$(echo "$CREATE_RESPONSE" | jq -r '.full_name')

if [ "$EMPLOYEE_NAME" = "Иванов Иван Иванович" ]; then
    echo -e "${GREEN}✓ Сотрудник создан: ID=$EMPLOYEE_ID, имя=$EMPLOYEE_NAME${NC}"
else
    echo -e "${RED}❌ Ошибка создания сотрудника${NC}"
    echo "$CREATE_RESPONSE" | jq .
    exit 1
fi

# Тест 3: Дублирование email (должно быть запрещено)
echo ""
echo "Тест 3: Проверка запрета дублирования email..."
DUPLICATE_RESPONSE=$(curl -s -X POST "$BASE_URL/employees" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "full_name": "Петров Петр Петрович",
    "role": "manager",
    "email": "ivanov@shopeasy.ru"
  }')

DUPLICATE_DETAIL=$(echo "$DUPLICATE_RESPONSE" | jq -r '.detail')
if [[ "$DUPLICATE_DETAIL" == *"Email уже занят"* ]]; then
    echo -e "${GREEN}✓ Дублирование email запрещено${NC}"
else
    echo -e "${RED}❌ Дублирование email не запрещено${NC}"
    echo "$DUPLICATE_RESPONSE" | jq .
    exit 1
fi

# Тест 4: Получение сотрудника по ID
echo ""
echo "Тест 4: Получение сотрудника по ID..."
GET_RESPONSE=$(curl -s -X GET "$BASE_URL/employees/$EMPLOYEE_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

GET_ID=$(echo "$GET_RESPONSE" | jq -r '.employee_id')
if [ "$GET_ID" = "$EMPLOYEE_ID" ]; then
    echo -e "${GREEN}✓ Сотрудник получен: ID=$GET_ID${NC}"
else
    echo -e "${RED}❌ Ошибка получения сотрудника${NC}"
    echo "$GET_RESPONSE" | jq .
    exit 1
fi

# Тест 5: Обновление сотрудника
echo ""
echo "Тест 5: Обновление сотрудника..."
UPDATE_RESPONSE=$(curl -s -X PUT "$BASE_URL/employees/$EMPLOYEE_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "full_name": "Иванов Иван Иванович (обновлен)",
    "role": "admin",
    "department": "Отдел маркетинга"
  }')

UPDATE_NAME=$(echo "$UPDATE_RESPONSE" | jq -r '.full_name')
UPDATE_ROLE=$(echo "$UPDATE_RESPONSE" | jq -r '.role')
UPDATE_DEPT=$(echo "$UPDATE_RESPONSE" | jq -r '.department')

if [ "$UPDATE_NAME" = "Иванов Иван Иванович (обновлен)" ] && [ "$UPDATE_ROLE" = "admin" ] && [ "$UPDATE_DEPT" = "Отдел маркетинга" ]; then
    echo -e "${GREEN}✓ Сотрудник обновлен: имя=$UPDATE_NAME, роль=$UPDATE_ROLE, отдел=$UPDATE_DEPT${NC}"
else
    echo -e "${RED}❌ Ошибка обновления сотрудника${NC}"
    echo "$UPDATE_RESPONSE" | jq .
    exit 1
fi

# Тест 6: Дублирование email при обновлении (должно быть запрещено)
echo ""
echo "Тест 6: Проверка запрета дублирования email при обновлении..."
# Создаем второго сотрудника
EMPLOYEE2_RESPONSE=$(curl -s -X POST "$BASE_URL/employees" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "full_name": "Петров Петр",
    "role": "manager",
    "email": "petrov@shopeasy.ru"
  }')

EMPLOYEE2_ID=$(echo "$EMPLOYEE2_RESPONSE" | jq -r '.employee_id')

# Пытаемся изменить email на существующий
CONFLICT_RESPONSE=$(curl -s -X PUT "$BASE_URL/employees/$EMPLOYEE2_ID" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"email": "ivanov@shopeasy.ru"}')

CONFLICT_DETAIL=$(echo "$CONFLICT_RESPONSE" | jq -r '.detail')
if [[ "$CONFLICT_DETAIL" == *"Email уже занят"* ]]; then
    echo -e "${GREEN}✓ Дублирование email при обновлении запрещено${NC}"
else
    echo -e "${RED}❌ Дублирование email при обновлении не запрещено${NC}"
    echo "$CONFLICT_RESPONSE" | jq .
    exit 1
fi

# Тест 7: Удаление сотрудника
echo ""
echo "Тест 7: Удаление сотрудника..."
# Создаем сотрудника для удаления
DEL_EMP_RESPONSE=$(curl -s -X POST "$BASE_URL/employees" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "full_name": "Удалить Сотрудник",
    "role": "manager",
    "email": "delete@shopeasy.ru"
  }')

DEL_EMP_ID=$(echo "$DEL_EMP_RESPONSE" | jq -r '.employee_id')

# Удаляем
curl -s -X DELETE "$BASE_URL/employees/$DEL_EMP_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN" > /dev/null

# Проверяем что удален
CHECK_DEL=$(curl -s -X GET "$BASE_URL/employees/$DEL_EMP_ID" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

CHECK_DETAIL=$(echo "$CHECK_DEL" | jq -r '.detail')
if [[ "$CHECK_DETAIL" == *"не найден"* ]]; then
    echo -e "${GREEN}✓ Сотрудник удален${NC}"
else
    echo -e "${RED}❌ Ошибка удаления сотрудника${NC}"
    echo "$CHECK_DEL" | jq .
    exit 1
fi

# Тест 8: Доступ без авторизации (должно быть запрещено)
echo ""
echo "Тест 8: Проверка запрета без авторизации..."
UNAUTH_RESPONSE=$(curl -s -X GET "$BASE_URL/employees")
UNAUTH_STATUS=$(echo "$UNAUTH_RESPONSE" | jq -r '.detail')

if [[ "$UNAUTH_STATUS" == *"Требуется аутентификация"* ]] || [[ "$UNAUTH_STATUS" == *"not_authenticated"* ]]; then
    echo -e "${GREEN}✓ Доступ без авторизации запрещен${NC}"
else
    echo -e "${RED}❌ Доступ без авторизации не запрещен${NC}"
    echo "$UNAUTH_RESPONSE" | jq .
    exit 1
fi

# Тест 9: Доступ менеджера к сотрудникам (должно быть запрещено)
echo ""
echo "Тест 9: Проверка запрета для менеджера..."
MANAGER_ACCESS_RESPONSE=$(curl -s -X GET "$BASE_URL/employees" \
  -H "Authorization: Bearer $MANAGER_TOKEN")

MANAGER_STATUS=$(echo "$MANAGER_ACCESS_RESPONSE" | jq -r '.detail')
if [[ "$MANAGER_STATUS" == *"Недостаточно прав"* ]] || [[ "$MANAGER_STATUS" == *"forbidden"* ]]; then
    echo -e "${GREEN}✓ Доступ менеджера к сотрудникам запрещен${NC}"
else
    echo -e "${RED}❌ Доступ менеджера к сотрудникам не запрещен${NC}"
    echo "$MANAGER_ACCESS_RESPONSE" | jq .
    exit 1
fi

# Тест 10: Получение несуществующего сотрудника
echo ""
echo "Тест 10: Получение несуществующего сотрудника..."
NOT_FOUND_RESPONSE=$(curl -s -X GET "$BASE_URL/employees/99999" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

NOT_FOUND_DETAIL=$(echo "$NOT_FOUND_RESPONSE" | jq -r '.detail')
if [[ "$NOT_FOUND_DETAIL" == *"не найден"* ]]; then
    echo -e "${GREEN}✓ Несуществующий сотрудник не найден (404)${NC}"
else
    echo -e "${RED}❌ Ошибка проверки несуществующего сотрудника${NC}"
    echo "$NOT_FOUND_RESPONSE" | jq .
    exit 1
fi

echo ""
echo "=== Все тесты для задачи 15 пройдены! ==="
