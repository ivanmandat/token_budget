#!/bin/bash
###############################################################################
# Token Budget System - Start Script
# Запускает Backend API и Frontend как фоновые процессы
###############################################################################

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Цвета для вывода
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       Token Budget System - Starting Services            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Загрузка переменных окружения
if [ -f .env ]; then
    echo -e "${BLUE}[1/5]${NC} Загрузка конфигурации из .env..."
    export $(cat .env | grep -v '^#' | xargs)
    echo -e "${GREEN}   ✅ Конфигурация загружена${NC}"
else
    echo -e "${YELLOW}   ⚠️  Файл .env не найден, используются дефолтные значения${NC}"
fi

# Установка дефолтных значений
BACKEND_PORT=${BACKEND_PORT:-8000}
BACKEND_HOST=${BACKEND_HOST:-0.0.0.0}
FRONTEND_PORT=${FRONTEND_PORT:-3000}
FRONTEND_HOST=${FRONTEND_HOST:-0.0.0.0}

echo ""
echo -e "${BLUE}[2/5]${NC} Проверка существующих процессов..."

# Проверка PID файлов
if [ -f /tmp/backend-budget.pid ] && kill -0 $(cat /tmp/backend-budget.pid) 2>/dev/null; then
    echo -e "${RED}   ❌ Backend уже запущен (PID: $(cat /tmp/backend-budget.pid))${NC}"
    BACKEND_RUNNING=1
else
    BACKEND_RUNNING=0
fi

if [ -f /tmp/frontend-budget.pid ] && kill -0 $(cat /tmp/frontend-budget.pid) 2>/dev/null; then
    echo -e "${RED}   ❌ Frontend уже запущен (PID: $(cat /tmp/frontend-budget.pid))${NC}"
    FRONTEND_RUNNING=1
else
    FRONTEND_RUNNING=0
fi

if [ $BACKEND_RUNNING -eq 1 ] || [ $FRONTEND_RUNNING -eq 1 ]; then
    echo ""
    echo -e "${YELLOW}   Используйте ./stop.sh для остановки существующих процессов${NC}"
    exit 1
fi

echo -e "${GREEN}   ✅ Порты свободны${NC}"

# Запуск Backend
echo ""
echo -e "${BLUE}[3/5]${NC} Запуск Backend API..."
cd "$PROJECT_ROOT/backend"

if [ ! -d "venv" ]; then
    echo -e "${RED}   ❌ Virtual environment не найден${NC}"
    echo -e "${YELLOW}   Создайте его: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt${NC}"
    exit 1
fi

source venv/bin/activate
nohup python main.py > /tmp/backend-budget.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > /tmp/backend-budget.pid
echo -e "${GREEN}   ✅ Backend запущен (PID: $BACKEND_PID, Port: $BACKEND_PORT)${NC}"

# Запуск Frontend
echo ""
echo -e "${BLUE}[4/5]${NC} Запуск Frontend..."
cd "$PROJECT_ROOT/frontend"

if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}   ⚠️  node_modules не найдены, устанавливаю зависимости...${NC}"
    npm install
fi

nohup npm run dev -- --host $FRONTEND_HOST --port $FRONTEND_PORT > /tmp/frontend-budget.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > /tmp/frontend-budget.pid
echo -e "${GREEN}   ✅ Frontend запущен (PID: $FRONTEND_PID, Port: $FRONTEND_PORT)${NC}"

# Проверка статуса
echo ""
echo -e "${BLUE}[5/5]${NC} Проверка статуса сервисов..."
sleep 2

if kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${GREEN}   ✅ Backend работает${NC}"
else
    echo -e "${RED}   ❌ Backend не запустился, проверьте /tmp/backend-budget.log${NC}"
fi

if kill -0 $FRONTEND_PID 2>/dev/null; then
    echo -e "${GREEN}   ✅ Frontend работает${NC}"
else
    echo -e "${RED}   ❌ Frontend не запустился, проверьте /tmp/frontend-budget.log${NC}"
fi

# Итоговая информация
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              🚀 Система успешно запущена!                 ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📊 Информация о сервисах:${NC}"
echo -e "   Backend API:  http://localhost:$BACKEND_PORT"
echo -e "   Frontend:     http://localhost:$FRONTEND_PORT/budget/"
echo -e "   Production:   https://llm.krit.pro/budget/"
echo ""
echo -e "${BLUE}📝 Логи:${NC}"
echo -e "   Backend:  tail -f /tmp/backend-budget.log"
echo -e "   Frontend: tail -f /tmp/frontend-budget.log"
echo ""
echo -e "${BLUE}🛑 Остановка:${NC}"
echo -e "   ./stop.sh"
echo ""
echo -e "${BLUE}📁 PID файлы:${NC}"
echo -e "   Backend:  /tmp/backend-budget.pid"
echo -e "   Frontend: /tmp/frontend-budget.pid"
echo ""

