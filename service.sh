#!/bin/bash
# Скрипт управления Token Budget API сервисом

SERVICE_FILE="token-budget-api.service"
SERVICE_PATH="/etc/systemd/system/$SERVICE_FILE"
CURRENT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$1" in
    install)
        echo "[>] Установка Token Budget API как systemd сервис..."
        
        # Копируем service файл
        sudo cp "$CURRENT_DIR/$SERVICE_FILE" "$SERVICE_PATH"
        
        # Перезагружаем systemd
        sudo systemctl daemon-reload
        
        # Включаем автозапуск
        sudo systemctl enable token-budget-api.service
        
        echo "[+] Сервис установлен!"
        echo "[i] Используйте: sudo systemctl start token-budget-api"
        ;;
        
    uninstall)
        echo "[>] Удаление Token Budget API сервиса..."
        
        # Останавливаем сервис
        sudo systemctl stop token-budget-api.service 2>/dev/null
        
        # Отключаем автозапуск
        sudo systemctl disable token-budget-api.service 2>/dev/null
        
        # Удаляем файл
        sudo rm -f "$SERVICE_PATH"
        
        # Перезагружаем systemd
        sudo systemctl daemon-reload
        
        echo "[+] Сервис удалён!"
        ;;
        
    start)
        echo "[>] Запуск Token Budget API..."
        sudo systemctl start token-budget-api.service
        echo "[+] Запущено!"
        ;;
        
    stop)
        echo "[>] Остановка Token Budget API..."
        sudo systemctl stop token-budget-api.service
        echo "[+] Остановлено!"
        ;;
        
    restart)
        echo "[>] Перезапуск Token Budget API..."
        sudo systemctl restart token-budget-api.service
        echo "[+] Перезапущено!"
        ;;
        
    status)
        sudo systemctl status token-budget-api.service
        ;;
        
    logs)
        echo "[i] Логи Token Budget API (Ctrl+C для выхода):"
        sudo journalctl -u token-budget-api.service -f
        ;;
        
    logs-full)
        echo "[i] Полные логи Token Budget API:"
        sudo journalctl -u token-budget-api.service --no-pager
        ;;
        
    *)
        echo "Token Budget API Service Manager"
        echo ""
        echo "Использование: $0 {command}"
        echo ""
        echo "Команды:"
        echo "  install      - Установить сервис"
        echo "  uninstall    - Удалить сервис"
        echo "  start        - Запустить сервис"
        echo "  stop         - Остановить сервис"
        echo "  restart      - Перезапустить сервис"
        echo "  status       - Показать статус сервиса"
        echo "  logs         - Показать логи в реальном времени"
        echo "  logs-full    - Показать все логи"
        echo ""
        echo "Примеры:"
        echo "  $0 install       # Установка сервиса"
        echo "  $0 start         # Запуск"
        echo "  $0 restart       # Перезапуск после изменений"
        echo "  $0 logs          # Просмотр логов"
        exit 1
        ;;
esac

exit 0

