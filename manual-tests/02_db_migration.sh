#!/usr/bin/env bash
#
# Тестовый скрипт для проверки миграций БД
# Задача 2: Миграции БД и модели данных
#

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "========================================"
echo "ShopEasy - Database Migration Test"
echo "========================================"
echo ""

# Проверка доступности Docker
echo -e "${YELLOW}[1/4] Проверка Docker...${NC}"
if ! docker ps > /dev/null 2>&1; then
    echo -e "${RED}✗ Docker не запущен${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker запущен${NC}"

# Проверка доступности БД
echo ""
echo -e "${YELLOW}[2/4] Проверка подключения к БД...${NC}"
if ! docker exec shopeasy_db pg_isready -U shopeasy > /dev/null 2>&1; then
    echo -e "${RED}✗ БД недоступна. Запустите: docker-compose up -d${NC}"
    exit 1
fi
echo -e "${GREEN}✓ БД доступна${NC}"

# Применение миграций
echo ""
echo -e "${YELLOW}[3/4] Применение миграций Alembic...${NC}"
alembic upgrade head
echo -e "${GREEN}✓ Миграции применены${NC}"

# Проверка таблиц
echo ""
echo -e "${YELLOW}[4/4] Проверка созданных таблиц...${NC}"
TABLES=$(docker exec shopeasy_db psql -U shopeasy -d shopeasy -t -c "SELECT COUNT(*) FROM pg_tables WHERE schemaname = 'public' AND tablename != 'alembic_version';")
TABLES=$(echo $TABLES | tr -d ' ')

echo "Найдено таблиц: $TABLES"

if [ "$TABLES" -ge 13 ]; then
    echo -e "${GREEN}✓ Все 13 таблиц созданы${NC}"
else
    echo -e "${RED}✗ Ожидалось 13 таблиц, найдено: $TABLES${NC}"
    exit 1
fi

# Вывод списка таблиц
echo ""
echo "Список таблиц:"
docker exec shopeasy_db psql -U shopeasy -d shopeasy -c "\dt" | grep -E "^\s*public\s*\|"

echo ""
echo "========================================"
echo -e "${GREEN}✓ Все тесты миграций пройдены!${NC}"
echo "========================================"
echo ""
echo "Созданные таблицы:"
echo "  - customers (покупатели)"
echo "  - addresses (адреса)"
echo "  - employees (сотрудники)"
echo "  - suppliers (поставщики)"
echo "  - categories (категории)"
echo "  - products (товары)"
echo "  - inventory (склад)"
echo "  - inventory_logs (журнал движения)"
echo "  - orders (заказы)"
echo "  - order_items (позиции заказа)"
echo "  - payments (платежи)"
echo "  - shipments (отгрузки)"
echo "  - reviews (отзывы)"
echo ""
