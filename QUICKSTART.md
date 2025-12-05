# Token Budget System - Быстрый старт

## [>] Управление Backend API сервисом

### Основные команды

```bash
# Установка сервиса (первый раз)
./service.sh install

# Запуск
./service.sh start

# Остановка
./service.sh stop

# Перезапуск (после изменений в коде)
./service.sh restart

# Статус
./service.sh status

# Логи в реальном времени
./service.sh logs

# Все логи
./service.sh logs-full
```

### Проверка работы

```bash
# Health check
curl http://localhost:8000/health

# Список пользователей
curl http://localhost:8000/api/users | jq .

# Статистика пользователя
curl "http://localhost:8000/api/users/USER_ID/stats?days=7" | jq .
```

## [>] Обновление кода

### Backend API

```bash
# 1. Внесите изменения в код backend/

# 2. Перезапустите сервис
./service.sh restart

# 3. Проверьте логи
./service.sh logs
```

### Filter Function

```bash
# 1. Внесите изменения в token_budget_filter.py

# 2. Обновите функцию в OpenWebUI:
#    - Admin Panel → Functions
#    - Найдите "Token Budget Filter"
#    - Нажмите на три точки → Delete
#    - Import → выберите обновлённый файл
#    - Включите функцию и сделайте глобальной
```

### Frontend

```bash
cd frontend

# 1. Внесите изменения в src/

# 2. Перезапустите dev-сервер (Ctrl+C и снова npm run dev)
npm run dev

# Для production:
npm run build
```

## [DB] Работа с базой данных

### Просмотр данных

```bash
# Путь к БД
DB="/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"

# Последние использования токенов
sqlite3 $DB "SELECT datetime(timestamp, 'localtime') as time, 
                     user_id, tokens_used, model_name 
              FROM token_usage 
              ORDER BY timestamp DESC LIMIT 10;"

# Лимиты пользователей
sqlite3 $DB "SELECT user_id, monthly_limit, current_month_tokens, reset_date 
              FROM token_limits;"

# Дефолтный лимит
sqlite3 $DB "SELECT * FROM token_budget_config WHERE key='default_monthly_limit';"
```

### Инициализация таблиц

```bash
# Если таблицы ещё не созданы
python3 init_db.py
```

## [!] Устранение неполадок

### Backend не запускается

```bash
# 1. Проверьте логи
./service.sh logs

# 2. Проверьте что порт 8000 свободен
lsof -i :8000

# 3. Проверьте права на БД
ls -la /opt/open-webui/.../data/

# 4. Перезапустите
./service.sh restart
```

### Filter Function не считает токены

```bash
# 1. Проверьте логи OpenWebUI
tail -f /var/log/open-webui/open-webui.log | grep token_budget

# 2. Убедитесь что функция включена и глобальная
# Admin Panel → Functions → Token Budget Filter

# 3. Перезапустите OpenWebUI
sudo systemctl restart open-webui
```

### Frontend не загружается

```bash
cd frontend

# 1. Проверьте что Backend запущен
curl http://localhost:8000/health

# 2. Перезапустите dev-сервер
npm run dev

# 3. Проверьте порт в консоли браузера (обычно 5173)
```

## [*] Полезные ссылки

```
[API]      http://localhost:8000        - Backend API
[Docs]     http://localhost:8000/docs   - Swagger документация
[Frontend] http://localhost:5173        - Веб-интерфейс (в dev режиме)
[OpenWebUI] https://llm.krit.pro        - Основной интерфейс
```

## [#] Архитектура в картинках

```
┌─────────────────────────────────────────────────────────────┐
│                      USER REQUEST                           │
│                           ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  OpenWebUI → Filter Function (token_budget_filter)  │   │
│  │  [1] Проверяет лимит в БД                           │   │
│  │  [2] Если OK → отправляет к LLM                     │   │
│  │  [3] Получает ответ от LLM                          │   │
│  │  [4] Считает токены (tiktoken)                      │   │
│  │  [5] Сохраняет в БД (token_usage)                   │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  SQLite БД (webui.db)                               │   │
│  │  ├─ user (пользователи OpenWebUI)                  │   │
│  │  ├─ token_limits (лимиты пользователей)            │   │
│  │  ├─ token_usage (история использования)            │   │
│  │  └─ token_budget_config (настройки)                │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ↕                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Backend API (FastAPI) - systemd сервис             │   │
│  │  ├─ GET /api/users                                  │   │
│  │  ├─ PUT /api/users/{id}/limit                       │   │
│  │  ├─ GET /api/users/{id}/stats                       │   │
│  │  └─ PUT /api/config                                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ↕                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Frontend (React + Vite + Tailwind)                 │   │
│  │  └─ Веб-интерфейс для управления                   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## [@] Контакты

При возникновении проблем:

```
[1] Проверьте логи: ./service.sh logs
[2] Проверьте статус: ./service.sh status  
[3] Посмотрите в README.md раздел "Устранение неполадок"
```

