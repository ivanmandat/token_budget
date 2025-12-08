# Token Budget System для OpenWebUI v4.0.0

Полноценная система cost-based бюджетирования для OpenWebUI с веб-интерфейсом управления, актуальными ценами моделей (декабрь 2025), поддержкой тёмной темы и role-based доступом.

## 🚀 Quick Start

```bash
# 1. Настроить конфигурацию (опционально)
cp .env.example .env
nano .env  # Отредактировать порты и URLs если нужно

# 2. Запустить систему
./start.sh

# 3. Открыть веб-интерфейс
https://llm.krit.pro/budget/

# 4. Остановить систему
./stop.sh

# 5. Обновить Filter Function в OpenWebUI
# Admin Panel → Functions → Token Budget Filter
# Вставить код из token_budget_filter.py (v4.0.0)
```

**Готово!** 
- ✅ Backend API запущен на порту 8000
- ✅ Frontend запущен на порту 3000
- ✅ Система мониторит все запросы
- ✅ Админы видят всех пользователей
- ✅ Пользователи видят только свою статистику

## [*] Возможности

```
[+] Cost-based бюджетирование ($USD вместо токенов) ⭐ v3.0
[+] Актуальные цены моделей (декабрь 2025) - GPT-5.1, Claude 4, DeepSeek-R1, Gemini 3
[+] Dark Mode (светлая/тёмная тема) 🌙☀️ ⭐ v3.0
[+] Role-based доступ (Admin/User) 🔐 ⭐ v4.0
[+] Конфигурация через .env файл ⚙️ ⭐ v4.0
[+] Скрипты запуска/остановки (start.sh/stop.sh) 🚀 ⭐ v4.0
[+] Автоматическое создание БД в Filter Function 🛠️ ⭐ v4.0
[+] Автоматический подсчёт токенов через Filter Function
[+] Месячные бюджеты для каждого пользователя
[+] Индивидуальные цены для моделей с wildcards (gpt-5*, claude-*, deepseek*, *)
[+] Приоритетная система определения цен (100 > 50 > 1)
[+] Автоматический сброс счётчиков в начале месяца
[+] Современный веб-интерфейс (React + TypeScript + Tailwind)
[+] REST API с JWT авторизацией через OpenWebUI
[+] Детальная статистика с разбивкой по моделям и графиками
[+] Nginx reverse proxy через https://llm.krit.pro/budget/
[+] Настраиваемый дефолтный бюджет для новых пользователей
```

## [⚙️] Конфигурация

Все настройки системы вынесены в `.env` файл:

```bash
# Backend Configuration
BACKEND_PORT=8000              # Порт Backend API
BACKEND_HOST=0.0.0.0           # Host Backend API

# Frontend Configuration
FRONTEND_PORT=3000             # Порт Frontend dev server
FRONTEND_HOST=0.0.0.0          # Host Frontend

# OpenWebUI Configuration
OPENWEBUI_URL=https://llm.krit.pro                                # URL OpenWebUI
OPENWEBUI_DB_PATH=/opt/open-webui/.../webui.db                   # Путь к БД

# API Configuration
VITE_API_URL=/tb-api           # Base URL для API запросов

# Budget Configuration (опционально)
DEFAULT_MONTHLY_BUDGET=20.0    # Дефолтный бюджет для новых пользователей
```

**Скрипты управления:**
- `./start.sh` - Запуск Backend и Frontend
- `./stop.sh` - Остановка всех сервисов
- `./service.sh status` - Проверка статуса Backend
- `./watch_logs.sh` - Мониторинг логов

## [🔐] Система ролей (v4.0)

Система поддерживает два типа пользователей:

### Администратор (Admin)
```
✅ Просмотр всех пользователей
✅ Редактирование бюджетов любого пользователя
✅ Управление ценами моделей
✅ Изменение конфигурации системы
✅ Синхронизация пользователей
✅ Просмотр статистики всех пользователей
```

### Обычный пользователь (User)
```
✅ Просмотр своего бюджета и расходов
✅ Просмотр своей статистики
❌ Редактирование бюджета (только админ)
❌ Управление ценами моделей
❌ Просмотр других пользователей
```

**Авторизация:**
- Токен берется из `localStorage.token` (автоматически для пользователей OpenWebUI)
- Передается через `Authorization: Bearer <token>` header
- Роль проверяется через OpenWebUI API (`/api/v1/auths/me`)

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

Хранит бюджеты и текущие расходы для каждого пользователя (cost-based):

```sql
CREATE TABLE token_limits (
    user_id TEXT PRIMARY KEY,
    monthly_budget REAL NOT NULL DEFAULT 2.0,  -- Месячный бюджет в USD
    current_month_spent REAL DEFAULT 0.0,      -- Потрачено в этом месяце (USD)
    reset_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### token_usage

Детальная статистика использования с разбивкой по токенам и стоимости:

```sql
CREATE TABLE token_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    input_tokens INTEGER NOT NULL,        -- Входные токены
    output_tokens INTEGER NOT NULL,       -- Выходные токены
    cost_usd REAL NOT NULL,               -- Стоимость запроса в USD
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

### model_pricing

Таблица цен для разных моделей (cost-based система):

```sql
CREATE TABLE model_pricing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_pattern TEXT UNIQUE NOT NULL,
    input_price_per_1m REAL NOT NULL,   -- Цена за 1M входных токенов (USD)
    output_price_per_1m REAL NOT NULL,  -- Цена за 1M выходных токенов (USD)
    description TEXT,
    priority INTEGER DEFAULT 50,        -- Больше = выше приоритет
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Актуальные цены (декабрь 2025):**

| Pattern          | Input ($/1M) | Output ($/1M) | Description                |
|------------------|--------------|---------------|----------------------------|
| gpt-5.1*         | 3.00         | 12.00         | GPT-5.1 - Latest flagship  |
| gpt-5            | 1.25         | 10.00         | GPT-5 - Flagship model     |
| gpt-5-nano*      | 0.05         | 0.40          | GPT-5-nano - Ultra cheap   |
| claude-opus-4.1* | 15.00        | 75.00         | Claude Opus 4.1 - Premium  |
| claude-sonnet-4* | 3.00         | 15.00         | Claude Sonnet 4            |
| deepseek-r1*     | 0.55         | 2.19          | DeepSeek-R1 - Best price   |
| gemini-3.0-pro*  | 5.00         | 25.00         | Gemini 3.0 Pro             |
| *                | 1.00         | 3.00          | Дефолт для неизвестных     |

## [?] Использование

### Веб-интерфейс

**Адрес:** https://llm.krit.pro/budget/

**Возможности:**
- 📊 Просмотр всех пользователей и их бюджетов
- ✏️ Изменение месячного бюджета пользователя
- 📈 Детальная статистика с графиками расходов
- 💰 Управление ценами моделей (добавление, редактирование, удаление)
- ⚙️ Настройка дефолтного бюджета для новых пользователей
- 🔄 Синхронизация пользователей из OpenWebUI
- 🌙 Переключение между светлой/тёмной темой

**Dark Mode:**
- Кнопка 🌙/☀️ в правом верхнем углу
- Автоматическое сохранение выбора
- Адаптация всех таблиц, графиков и форм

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
          user_id, 
          input_tokens, 
          output_tokens, 
          cost_usd, 
          model_name 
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

### Управление ценами моделей

**Получить список актуальных цен:**

```bash
curl http://localhost:8000/api/model-pricing | jq .
```

**Создать новое правило цен:**

```bash
curl -X POST http://localhost:8000/api/model-pricing \
  -H "Content-Type: application/json" \
  -d '{
    "model_pattern": "anthropic/*",
    "input_price_per_1m": 3.00,
    "output_price_per_1m": 15.00,
    "description": "Anthropic Claude модели",
    "priority": 35
  }'
```

**Обновить правило:**

```bash
curl -X PUT http://localhost:8000/api/model-pricing/1 \
  -H "Content-Type: application/json" \
  -d '{
    "input_price_per_1m": 2.50,
    "output_price_per_1m": 12.00,
    "is_active": true
  }'
```

**Удалить правило:**

```bash
curl -X DELETE http://localhost:8000/api/model-pricing/5
```

**Обновление цен моделей (декабрь 2025):**

Для обновления цен до актуальных используйте скрипт:

```bash
python3 update_model_pricing_2025.py
```

Скрипт обновляет цены на:
- GPT-5.1, GPT-5, GPT-5-mini, GPT-5-nano ($0.05-$12.00)
- Claude Opus 4.1, Sonnet 4, 3.5 Sonnet ($3.00-$75.00)
- DeepSeek-R1, DeepSeek-Chat ($0.27-$2.19)
- Gemini 3.0 Pro, 2.5 Pro, Flash ($0.10-$25.00)

После обновления цен перезапустите Backend API:

```bash
./service.sh restart
```

### Управление через SQL

**Изменить цены модели:**

```bash
sqlite3 /path/to/webui.db \
  "UPDATE model_pricing SET input_price_per_1m = 2.00, output_price_per_1m = 8.00 
   WHERE model_pattern = 'gpt-4*';"

# После изменений перезапустите Backend API
./service.sh restart
```

**Добавить новое правило:**

```bash
sqlite3 /path/to/webui.db \
  "INSERT INTO model_pricing (model_pattern, input_price_per_1m, output_price_per_1m, description, priority)
   VALUES ('mistral/*', 1.50, 5.00, 'Mistral модели', 40);"
```

**Отключить правило:**

```bash
sqlite3 /path/to/webui.db \
  "UPDATE model_pricing SET is_active = 0 WHERE model_pattern = 'gemini-*';"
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

### update_model_pricing_2025.py

Скрипт для обновления цен моделей до актуальных (декабрь 2025):

```bash
# Обновить все цены моделей на актуальные
python3 update_model_pricing_2025.py
```

Скрипт выполняет:
- Создаёт резервную копию текущих цен
- Удаляет устаревшие правила (кроме локальных моделей)
- Добавляет актуальные цены для 20+ моделей:
  * GPT-5.1, GPT-5, GPT-5-mini, GPT-5-nano
  * Claude Opus 4.1, Sonnet 4, 3.5 Sonnet, Haiku
  * DeepSeek-R1, DeepSeek-Chat
  * Gemini 3.0 Pro, 2.5 Pro, Flash, Flash-Lite

После обновления перезапустите Backend API:

```bash
./service.sh restart
```

### migrate_to_cost_based.py

Скрипт миграции с token-based на cost-based систему (выполняется один раз):

```bash
python3 migrate_to_cost_based.py
```

Выполняет:
- Создаёт таблицу model_pricing
- Конвертирует token_limits → monthly_budget (USD)
- Обновляет token_usage для хранения стоимости
- Устанавливает дефолтные цены моделей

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

## [!] Последние обновления

### v4.0.0 - Рефакторинг и безопасность (декабрь 2025)

#### Role-based доступ 🔐
```
[+] Администраторы видят всех пользователей и могут управлять системой
[+] Обычные пользователи видят только свою статистику
[+] JWT авторизация через OpenWebUI API
[+] Проверка роли для каждого endpoint
```

#### Конфигурация через .env ⚙️
```
[+] Все параметры (порты, URLs, пути) в .env файле
[+] Пример конфигурации в .env.example
[+] Поддержка переменных окружения в Backend и Frontend
```

#### Скрипты управления 🚀
```
[+] start.sh - единый скрипт запуска Backend + Frontend
[+] stop.sh - корректная остановка всех процессов
[+] Автоматическая проверка портов и PID файлов
[+] Цветной вывод и информативные сообщения
```

#### Автоинициализация БД 🛠️
```
[+] Filter Function автоматически создает таблицы при первом запуске
[+] Дефолтные правила цен (*, priority=1)
[+] Защита от падения при неправильной структуре БД
[+] CREATE TABLE IF NOT EXISTS для всех таблиц
```

### v3.0.0 - Cost-based бюджетирование (декабрь 2025)

#### Обновлены цены моделей
```
GPT-5.1:         $3.00 / $12.00   (новейшая модель OpenAI)
GPT-5-nano:      $0.05 / $0.40    (самая дешевая!)
Claude Opus 4.1: $15.00 / $75.00  (премиум качество)
DeepSeek-R1:     $0.55 / $2.19    (лучшая цена для reasoning)
Gemini 3.0 Pro:  $5.00 / $25.00   (флагман Google)

Обновление: python3 update_model_pricing_2025.py
```

#### Добавлен Dark Mode
```
[+] Переключатель темы 🌙/☀️
[+] Адаптация всех таблиц и графиков
[+] Сохранение выбора темы
```

#### Исправлены критические баги
```
[x] Приоритеты моделей (ORDER BY DESC)
[x] Блокировка при превышении бюджета
[x] Улучшенные сообщения об ошибках
```

## [&] Автор

```
Token Budget System v3.0.0
Разработано для OpenWebUI
Декабрь 2025
```

## [*] Благодарности

```
[-] OpenWebUI  --> за отличную платформу
[-] tiktoken   --> за точный подсчёт токенов
[-] FastAPI    --> за удобный фреймворк
[-] React      --> за мощный UI фреймворк
```
