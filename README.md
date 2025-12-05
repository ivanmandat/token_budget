# Token Budget System для OpenWebUI

Полноценная система ограничения месячного использования токенов для OpenWebUI с веб-интерфейсом управления.

## [*] Возможности

```
[+] Автоматический подсчёт токенов через Filter Function
[+] Месячные лимиты для каждого пользователя
[+] Лимиты по моделям (GPT, DeepSeek, Ollama и др.) ⭐ NEW
[+] Безлимитные локальные модели ⭐ NEW
[+] Wildcards поддержка (gpt-*, ollama/*, *) ⭐ NEW
[+] Автоматический сброс счётчиков в начале месяца
[+] Веб-интерфейс для управления лимитами
[+] REST API для интеграции и управления
[+] Детальная статистика использования токенов
[+] Статистика по моделям ⭐ NEW
[+] Настраиваемый дефолтный лимит для новых пользователей
```

## [#] Архитектура

Система состоит из трёх компонентов:

```
┌────────────────────────────────────────────────────────────┐
│  1. Filter Function (token_budget_filter.py)              │
│     - Перехватывает запросы и ответы в OpenWebUI          │
│     - Проверяет лимиты перед отправкой запроса к LLM       │
│     - Подсчитывает реальные токены из ответов              │
│     - Записывает статистику в БД                           │
├────────────────────────────────────────────────────────────┤
│  2. Backend API (FastAPI)                                  │
│     - REST API для управления лимитами и статистикой       │
│     - Работает напрямую с БД OpenWebUI                     │
│     - Доступен на порту 8000                               │
├────────────────────────────────────────────────────────────┤
│  3. Frontend (React + TypeScript + Vite + Tailwind)       │
│     - Современный веб-интерфейс для администрирования      │
│     - Управление лимитами пользователей                    │
│     - Просмотр статистики и графиков                       │
│     - Настройка системных параметров                       │
└────────────────────────────────────────────────────────────┘
```

## [>] Установка

### Предварительные требования

```
[-] OpenWebUI установлен и работает
[-] Python 3.8+
[-] Node.js 18+ (для frontend)
[-] Доступ к БД OpenWebUI
```

### 1. Filter Function

**Установка в OpenWebUI:**

```
[1] Откройте OpenWebUI --> Admin Panel --> Functions
[2] Нажмите Import
[3] Загрузите файл token_budget_filter.py
[4] Включите функцию (переключатель справа)
[5] Сделайте функцию глобальной (кнопка ... --> Global)
```

**Проверка установки:**

Откройте чат в OpenWebUI и отправьте тестовое сообщение. Функция должна:

```
[x] Проверить лимит перед отправкой
[x] Подсчитать токены из ответа
[x] Записать статистику в БД
```

**Зависимости:**

Filter Function использует библиотеку `tiktoken` для точного подсчёта токенов:

```bash
# Если OpenWebUI запущен через Docker
docker exec -it open-webui pip install tiktoken

# Если OpenWebUI установлен локально
pip install tiktoken
```

### 2. Backend API

**Установка зависимостей:**

```bash
cd backend
pip install -r requirements.txt
```

**Настройка:**

Создайте файл `backend/env.txt` с настройками:

```env
OPENWEBUI_DB_PATH=/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db
OPENWEBUI_URL=https://llm.krit.pro
OPENWEBUI_API_KEY=your_api_key_here
BACKEND_PORT=8000
```

```
[!] Примечание: API ключ НЕ используется в текущей реализации,
    так как Backend работает напрямую с БД.
```

**Запуск вручную:**

```bash
cd backend
export $(cat env.txt | grep -v '^#' | xargs)
python3 main.py
```

**Запуск как systemd сервис (рекомендуется):**

```bash
# Установка сервиса
./service.sh install

# Запуск сервиса
./service.sh start

# Проверка статуса
./service.sh status

# Просмотр логов в реальном времени
./service.sh logs
```

После установки сервис будет:
```
[+] Автоматически запускаться при загрузке системы
[+] Перезапускаться при ошибках
[+] Логировать работу в systemd journal
```

Backend будет доступен на `http://localhost:8000`

**API Endpoints:**

```
[GET]  /health                              --> проверка работоспособности
[GET]  /api/users                           --> список пользователей с лимитами
[PUT]  /api/users/{user_id}/limit           --> обновление лимита пользователя
[GET]  /api/users/{user_id}/stats           --> статистика пользователя
[GET]  /api/config                          --> получение конфигурации
[PUT]  /api/config                          --> обновление дефолтного лимита
[POST] /api/sync                            --> синхронизация пользователей

Model Limits (NEW):
[GET]  /api/model-limits                    --> список правил лимитов моделей
[GET]  /api/model-limits/{id}               --> получить правило
[POST] /api/model-limits                    --> создать правило
[PUT]  /api/model-limits/{id}               --> обновить правило
[DELETE] /api/model-limits/{id}             --> удалить правило
[GET]  /api/model-limits/stats/by-model     --> статистика по моделям
```

### 3. Frontend

**Установка зависимостей:**

```bash
cd frontend
npm install
```

**Запуск dev-сервера:**

```bash
npm run dev
```

Frontend будет доступен на `http://localhost:5173`

**Production сборка:**

```bash
npm run build
# Статические файлы будут в папке dist/
```

## [DB] База данных

Система использует существующую БД OpenWebUI и создаёт 4 дополнительные таблицы:

### token_limits

Хранит лимиты и текущее использование для каждого пользователя:

```sql
CREATE TABLE token_limits (
    user_id TEXT PRIMARY KEY,
    monthly_limit BIGINT NOT NULL DEFAULT 1000000,
    current_month_tokens BIGINT DEFAULT 0,
    reset_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### token_usage

Детальная статистика использования токенов:

```sql
CREATE TABLE token_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tokens_used INTEGER NOT NULL,
    model_name TEXT,
    request_id TEXT
);
```

### token_budget_config

Системная конфигурация:

```sql
CREATE TABLE token_budget_config (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### model_limits (NEW)

Правила лимитов для разных моделей:

```sql
CREATE TABLE model_limits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_pattern TEXT NOT NULL UNIQUE,
    monthly_limit BIGINT,                     -- NULL = безлимит
    description TEXT,
    priority INTEGER DEFAULT 100,             -- Меньше = выше приоритет
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Дефолтные правила:**

| Pattern       | Limit       | Description                    |
|---------------|-------------|--------------------------------|
| gpt-4*        | 500,000     | GPT-4 модели (строгий лимит)   |
| gpt-5*        | 500,000     | GPT-5 модели (строгий лимит)   |
| deepseek-*    | 2,000,000   | DeepSeek (дешевле GPT)         |
| ollama/*      | NULL        | Локальные модели (безлимит)    |
| */llama*      | NULL        | Все Llama модели (безлимит)    |
| gemini-*      | 1,500,000   | Google Gemini                  |
| *             | 1,000,000   | Дефолт для всех остальных      |

## [?] Использование

### Проверка работы Filter Function

**1. Просмотр логов OpenWebUI:**

```bash
tail -f /var/log/open-webui/open-webui.log | grep token_budget
```

При запросе в чат вы должны увидеть:

```
INFO | function_token_budget_filter:inlet: User xxx: 0/1,000,000 tokens used, request approved (~50 estimated)
INFO | function_token_budget_filter:outlet: [OK] User xxx used 150 tokens for model gpt-4
```

**2. Проверка записей в БД:**

```bash
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT datetime(timestamp, 'localtime') as time, 
          user_id, tokens_used, model_name 
   FROM token_usage 
   ORDER BY timestamp DESC LIMIT 5;"
```

### Управление лимитами через Frontend

```
[1] Откройте http://localhost:5173
[2] Нажмите "Синхронизация пользователей" для загрузки данных
[3] Найдите нужного пользователя в списке
[4] Нажмите "Изменить лимит"
[5] Установите новый лимит и сохраните
[6] Нажмите "Статистика" для просмотра детальной информации
```

### Управление через API

**Получить список пользователей:**

```bash
curl http://localhost:8000/api/users
```

**Обновить лимит пользователя:**

```bash
curl -X PUT http://localhost:8000/api/users/USER_ID/limit \
  -H "Content-Type: application/json" \
  -d '{"monthly_limit": 2000000}'
```

**Получить статистику пользователя за последние 30 дней:**

```bash
curl http://localhost:8000/api/users/USER_ID/stats?days=30
```

**Обновить дефолтный лимит:**

```bash
curl -X PUT http://localhost:8000/api/config \
  -H "Content-Type: application/json" \
  -d '{"default_monthly_limit": 1500000}'
```

### Управление лимитами моделей (NEW)

**Получить список правил:**

```bash
curl http://localhost:8000/api/model-limits/ | jq .
```

**Создать новое правило:**

```bash
curl -X POST http://localhost:8000/api/model-limits/ \
  -H "Content-Type: application/json" \
  -d '{
    "model_pattern": "anthropic/*",
    "monthly_limit": 1200000,
    "description": "Anthropic Claude модели",
    "priority": 35
  }'
```

**Обновить правило:**

```bash
curl -X PUT http://localhost:8000/api/model-limits/1 \
  -H "Content-Type: application/json" \
  -d '{
    "monthly_limit": 600000,
    "is_active": true
  }'
```

**Удалить правило:**

```bash
curl -X DELETE http://localhost:8000/api/model-limits/5
```

**Статистика по моделям:**

```bash
curl "http://localhost:8000/api/model-limits/stats/by-model?days=30" | jq .
```

### Управление через SQL

**Изменить лимит модели:**

```bash
sqlite3 /path/to/webui.db \
  "UPDATE model_limits SET monthly_limit = 800000 WHERE model_pattern = 'gpt-4*';"

# После изменений перезапустите OpenWebUI
sudo systemctl restart open-webui
```

**Добавить новое правило:**

```bash
sqlite3 /path/to/webui.db \
  "INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
   VALUES ('mistral/*', 1500000, 'Mistral модели', 40);"
```

**Отключить правило:**

```bash
sqlite3 /path/to/webui.db \
  "UPDATE model_limits SET is_active = 0 WHERE model_pattern = 'gemini-*';"
```

## [~] Утилиты

### init_db.py

Скрипт для инициализации базовых таблиц и создания начальных записей:

```bash
python3 init_db.py
```

Скрипт выполняет:

```
[-] Создаёт таблицы token_limits, token_usage, token_budget_config
[-] Добавляет записи в token_limits для всех пользователей OpenWebUI
[-] Устанавливает дефолтный лимит 1,000,000 токенов
```

### migrate_model_limits.py (NEW)

Скрипт для создания таблицы model_limits и настройки правил:

```bash
# Применить миграцию (создать таблицу + дефолтные правила)
python3 migrate_model_limits.py

# Просмотр текущих правил
python3 migrate_model_limits.py show
```

Создаёт 9 дефолтных правил для разных моделей (GPT, DeepSeek, Ollama, и т.д.)

### service.sh

Скрипт управления Backend API как systemd сервисом:

```bash
# Установка сервиса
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

# Удаление сервиса
./service.sh uninstall
```

**Преимущества запуска как сервис:**

```
[+] Автоматический запуск при старте системы
[+] Автоматический перезапуск при ошибках
[+] Централизованное управление логами
[+] Запуск от имени пользователя (не root)
[+] Изоляция от текущей сессии терминала
```

## [i] Особенности реализации

### Подсчёт токенов

Filter Function использует библиотеку `tiktoken` для максимально точного подсчёта токенов:

```python
import tiktoken

encoding = tiktoken.encoding_for_model("gpt-4")
tokens = encoding.encode(text)
```

```
[!] Если tiktoken недоступен, используется упрощённая оценка 
    (~4 символа на токен)
```

### Лимиты по моделям (NEW)

Filter Function v2.0.0 поддерживает гибкие лимиты в зависимости от модели:

```python
# Логика определения лимита
def get_effective_limit(user_id, model_name):
    # 1. Ищем правило для модели в model_limits
    model_limit = match_pattern(model_name)
    
    # 2. Если model_limit = NULL -> безлимит
    if model_limit is None:
        return UNLIMITED
    
    # 3. Используем MIN(model_limit, user_limit)
    return min(model_limit, user_limit)
```

**Wildcards поддержка:**

```
gpt-4*        --> gpt-4, gpt-4-turbo, gpt-4o
ollama/*      --> ollama/llama3, ollama/mistral
*/llama*      --> anything/llama2, ollama/llama3
*             --> любая модель (catch-all)
```

### Автоматический сброс лимитов

При каждом запросе Filter Function проверяет:

```
[-] Если текущий месяц изменился --> сбрасывает current_month_tokens в 0
[-] Обновляет reset_date на первое число следующего месяца
```

### Блокировка при превышении лимита

Если пользователь превысил месячный лимит, Filter Function:

```
[1] Блокирует запрос в inlet (до отправки к LLM)
[2] Выбрасывает исключение с понятным сообщением:

    "Monthly token limit exceeded. 
     Used: 1,234,567/1,000,000 tokens. 
     Reset date: 2025-01-01. 
     Request would use ~150 tokens."
```

### Работа с БД

Backend НЕ использует API ключ OpenWebUI. Вместо этого он:

```
[x] Напрямую подключается к SQLite БД OpenWebUI
[x] Читает пользователей из таблицы user
[x] Управляет таблицами token_limits, token_usage, token_budget_config
```

Это исключает проблемы с:

```
[-] Невалидными API ключами
[-] SSL сертификатами
[-] Доступом к API
```

## [=] Структура проекта

```
token_budget/
├── token_budget_filter.py       # Filter Function v2.0.0 для OpenWebUI
├── init_db.py                   # Скрипт инициализации БД
├── migrate_model_limits.py      # Миграция для model_limits (NEW)
├── service.sh                   # Управление Backend как сервисом
├── token-budget-api.service     # Systemd unit файл
├── backend/                     # Backend API v2.0.0 (FastAPI)
│   ├── main.py                  # Главный файл приложения
│   ├── database.py              # Работа с БД
│   ├── models.py                # Pydantic модели
│   ├── env.txt                  # Конфигурация (создать вручную)
│   ├── requirements.txt         # Python зависимости
│   └── api/
│       ├── users_simple.py      # API endpoints для пользователей
│       ├── config.py            # API endpoints для конфигурации
│       └── model_limits.py      # API endpoints для лимитов моделей (NEW)
└── frontend/                    # Frontend (React + Vite + Tailwind)
    ├── src/
    │   ├── components/          # React компоненты
    │   │   ├── UserList.tsx     # Список пользователей
    │   │   ├── UserLimitForm.tsx # Форма редактирования лимита
    │   │   ├── StatsChart.tsx   # График статистики
    │   │   ├── ConfigPanel.tsx  # Панель настроек
    │   │   └── UserStatsModal.tsx # Модальное окно статистики
    │   ├── pages/
    │   │   └── Dashboard.tsx    # Главная страница
    │   ├── services/
    │   │   └── api.ts           # API клиент
    │   └── App.tsx
    ├── package.json
    ├── vite.config.ts
    └── tailwind.config.js
```

## [!] Устранение неполадок

### Проблема: Filter Function не считает токены

**Решение:**

```
[1] Проверьте логи OpenWebUI:
    tail -f /var/log/open-webui/open-webui.log | grep token_budget

[2] Убедитесь что функция:
    [-] Включена (зелёный переключатель)
    [-] Глобальная (... --> Global)

[3] Перезапустите OpenWebUI:
    sudo systemctl restart open-webui
```

### Проблема: Backend не видит пользователей

**Решение:**

Проверьте путь к БД в `backend/env.txt`:

```bash
# Найти БД OpenWebUI
find /opt/open-webui -name "webui.db"
```

Обновите `OPENWEBUI_DB_PATH` в `env.txt` и перезапустите Backend.

### Проблема: Frontend показывает CORS ошибки

**Решение:**

В `frontend/vite.config.ts` уже настроен proxy:

```typescript
server: {
  proxy: {
    '/api': 'http://localhost:8000'
  }
}
```

```
[!] Убедитесь что:
    [-] Backend запущен на порту 8000
    [-] Frontend запущен через npm run dev
```

### Проблема: Database is locked

**Решение:**

Если OpenWebUI использует БД, могут возникать блокировки:

```
[1] Используйте WAL режим (уже включён в коде):
    conn.execute("PRAGMA journal_mode=WAL")

[2] Проверьте права доступа к директории БД:
    ls -la /opt/open-webui/.../data/

[!] Директория должна быть доступна для записи
```

## [%] Производительность

```
┌──────────────────────────────────────────────────────┐
│  Компонент          │  Задержка                      │
├─────────────────────┼────────────────────────────────┤
│  Filter Function    │  ~50-100ms на запрос           │
│  Backend API        │  ~10-50ms на запрос            │
│  Frontend           │  1-2 секунды загрузка          │
└──────────────────────────────────────────────────────┘
```

## [^] Безопасность

```
[+] Backend работает локально (не открывает порты в интернет)
[+] Прямой доступ к БД (без промежуточного API)
[+] Нет передачи чувствительных данных по сети
[+] Все данные хранятся в защищённой БД OpenWebUI
```

## [@] Лицензия

```
MIT License - используйте свободно в своих проектах
```

## [&] Автор

```
Token Budget System
Разработано для OpenWebUI
```

## [*] Благодарности

```
[-] OpenWebUI  --> за отличную платформу
[-] tiktoken   --> за точный подсчёт токенов
[-] FastAPI    --> за удобный фреймворк
[-] React      --> за мощный UI фреймворк
```
