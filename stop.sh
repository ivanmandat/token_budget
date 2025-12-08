#!/bin/bash
###############################################################################
# Token Budget System - Stop Script
# Останавливает Backend API и Frontend
###############################################################################

# Цвета для вывода
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       Token Budget System - Stopping Services            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

STOPPED=0

# Остановка Backend
echo -e "${BLUE}[1/3]${NC} Остановка Backend API..."
if [ -f /tmp/backend-budget.pid ]; then
    BACKEND_PID=$(cat /tmp/backend-budget.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        kill $BACKEND_PID 2>/dev/null
        sleep 1
        
        # Если процесс всё ещё работает, убить принудительно
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill -9 $BACKEND_PID 2>/dev/null
            echo -e "${YELLOW}   ⚠️  Backend остановлен принудительно (SIGKILL)${NC}"
        else
            echo -e "${GREEN}   ✅ Backend остановлен (PID: $BACKEND_PID)${NC}"
        fi
        STOPPED=$((STOPPED + 1))
    else
        echo -e "${YELLOW}   ⚠️  Backend не запущен (PID файл существует, но процесса нет)${NC}"
    fi
    rm -f /tmp/backend-budget.pid
else
    echo -e "${YELLOW}   ⚠️  Backend PID файл не найден${NC}"
fi

# Остановка Frontend
echo ""
echo -e "${BLUE}[2/3]${NC} Остановка Frontend..."
if [ -f /tmp/frontend-budget.pid ]; then
    FRONTEND_PID=$(cat /tmp/frontend-budget.pid)
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        kill $FRONTEND_PID 2>/dev/null
        sleep 1
        
        # Если процесс всё ещё работает, убить принудительно
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill -9 $FRONTEND_PID 2>/dev/null
            echo -e "${YELLOW}   ⚠️  Frontend остановлен принудительно (SIGKILL)${NC}"
        else
            echo -e "${GREEN}   ✅ Frontend остановлен (PID: $FRONTEND_PID)${NC}"
        fi
        STOPPED=$((STOPPED + 1))
    else
        echo -e "${YELLOW}   ⚠️  Frontend не запущен (PID файл существует, но процесса нет)${NC}"
    fi
    rm -f /tmp/frontend-budget.pid
else
    echo -e "${YELLOW}   ⚠️  Frontend PID файл не найден${NC}"
fi

# Дополнительная очистка (на случай если PID файлы потеряны)
echo ""
echo -e "${BLUE}[3/3]${NC} Дополнительная очистка процессов..."

# Найти и убить процессы по имени
BACKEND_KILLED=$(pkill -f "python.*main.py" 2>/dev/null && echo "yes" || echo "no")
FRONTEND_KILLED=$(pkill -f "vite.*--port" 2>/dev/null && echo "yes" || echo "no")

if [ "$BACKEND_KILLED" == "yes" ]; then
    echo -e "${YELLOW}   ⚠️  Найдены и остановлены дополнительные Backend процессы${NC}"
    STOPPED=$((STOPPED + 1))
fi

if [ "$FRONTEND_KILLED" == "yes" ]; then
    echo -e "${YELLOW}   ⚠️  Найдены и остановлены дополнительные Frontend процессы${NC}"
    STOPPED=$((STOPPED + 1))
fi

if [ "$BACKEND_KILLED" == "no" ] && [ "$FRONTEND_KILLED" == "no" ]; then
    echo -e "${GREEN}   ✅ Дополнительных процессов не найдено${NC}"
fi

# Очистка лог файлов (опционально)
# Раскомментируйте если хотите удалять логи при остановке
# rm -f /tmp/backend-budget.log /tmp/frontend-budget.log

# Итоговая информация
echo ""
if [ $STOPPED -gt 0 ]; then
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║              🛑 Система остановлена!                      ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
else
    echo -e "${YELLOW}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║         ⚠️  Нет запущенных процессов для остановки       ║${NC}"
    echo -e "${YELLOW}╚════════════════════════════════════════════════════════════╝${NC}"
fi

echo ""
echo -e "${BLUE}📝 Логи сохранены:${NC}"
if [ -f /tmp/backend-budget.log ]; then
    echo -e "   Backend:  /tmp/backend-budget.log ($(wc -l < /tmp/backend-budget.log) строк)"
fi
if [ -f /tmp/frontend-budget.log ]; then
    echo -e "   Frontend: /tmp/frontend-budget.log ($(wc -l < /tmp/frontend-budget.log) строк)"
fi
echo ""
echo -e "${BLUE}🚀 Для запуска:${NC}"
echo -e "   ./start.sh"
echo ""

