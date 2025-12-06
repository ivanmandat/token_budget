#!/bin/bash
# Скрипт для мониторинга логов Token Budget System

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  МОНИТОРИНГ ЛОГОВ TOKEN BUDGET SYSTEM"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Выберите режим:"
echo "  1) Все логи OpenWebUI (полные)"
echo "  2) Только Budget/Cost логи (фильтрованные)"
echo "  3) Только ошибки"
echo "  4) Real-time мониторинг"
echo ""
read -p "Ввод (1-4): " choice

case $choice in
  1)
    echo "[>] Показываю все логи OpenWebUI..."
    journalctl -u open-webui -f --since "10 minutes ago"
    ;;
  2)
    echo "[>] Фильтрую логи Budget/Cost/Model/Pricing..."
    journalctl -u open-webui -f --since "10 minutes ago" | grep -E "(Budget|Cost|Model|pricing|inlet|outlet|spent)" --color=always
    ;;
  3)
    echo "[>] Показываю только ошибки..."
    journalctl -u open-webui -f --since "10 minutes ago" -p err
    ;;
  4)
    echo "[>] Real-time мониторинг с подсветкой..."
    journalctl -u open-webui -f | grep -E "(Budget|Cost|inlet|outlet|matched|spent|\$[0-9])" --color=always
    ;;
  *)
    echo "Неверный выбор"
    ;;
esac
