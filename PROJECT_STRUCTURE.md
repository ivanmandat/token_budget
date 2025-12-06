# Структура проекта Token Budget System v3.0.0

```
token_budget/
│
├── [CORE] Основные компоненты
│   ├── token_budget_filter.py          # Filter Function v3.0.0 для OpenWebUI
│   ├── backend/                         # Backend API (FastAPI)
│   │   ├── main.py                      # Главный файл приложения
│   │   ├── database.py                  # Работа с БД
│   │   ├── models.py                    # Pydantic модели
│   │   ├── requirements.txt             # Python зависимости
│   │   ├── venv/                        # Виртуальное окружение Python
│   │   └── api/
│   │       ├── users.py                 # Users endpoints
│   │       ├── users_simple.py          # Simplified users endpoints
│   │       ├── config.py                # Config endpoints
│   │       └── model_pricing.py         # Model pricing endpoints
│   └── frontend/                        # Frontend (React + TypeScript + Vite)
│       ├── src/
│       │   ├── components/              # React компоненты
│       │   │   ├── UserList.tsx         # Таблица пользователей
│       │   │   ├── UserLimitForm.tsx    # Форма редактирования бюджета
│       │   │   ├── UserStatsModal.tsx   # Модальное окно статистики
│       │   │   ├── StatsChart.tsx       # График расходов
│       │   │   ├── ConfigPanel.tsx      # Панель настроек
│       │   │   └── ModelPricingPanel.tsx # Панель цен моделей
│       │   ├── pages/
│       │   │   └── Dashboard.tsx        # Главная страница
│       │   ├── services/
│       │   │   └── api.ts               # API клиент
│       │   ├── App.tsx
│       │   └── main.tsx
│       ├── package.json
│       ├── vite.config.ts               # Vite конфигурация (base: '/budget/')
│       └── tailwind.config.js           # Tailwind (darkMode: 'class')
│
├── [UTILS] Утилиты и скрипты
│   ├── init_db.py                       # Инициализация таблиц БД
│   ├── migrate_to_cost_based.py         # Миграция token → cost-based
│   ├── update_model_pricing_2025.py     # Обновление цен (декабрь 2025)
│   ├── service.sh                       # Управление Backend API сервисом
│   ├── token-budget-api.service         # Systemd unit файл
│   └── watch_logs.sh                    # Просмотр логов (опционально)
│
└── [DOCS] Документация
    ├── README.md                        # Главная документация (установка, API, использование)
    ├── CHANGELOG.md                     # История изменений по версиям
    ├── NGINX_SETUP.md                   # Настройка nginx proxy
    └── PRICING_UPDATE_2025.md           # Сводка обновления цен 2025

```

## Краткое описание компонентов

### [CORE] Основные компоненты

**token_budget_filter.py** (v3.0.0)
- Filter Function для OpenWebUI
- Перехватывает запросы/ответы
- Считает токены и стоимость
- Проверяет бюджеты пользователей
- **Обновлено:** ORDER BY priority DESC (исправлена сортировка)

**backend/** - Backend API
- FastAPI приложение на порту 8000
- REST API для управления бюджетами и ценами
- Прямое подключение к БД OpenWebUI
- Endpoints: /users, /config, /model-pricing, /sync

**frontend/** - Frontend
- React + TypeScript + Vite + Tailwind CSS
- Доступен через https://llm.krit.pro/budget/
- Управление бюджетами пользователей
- Управление ценами моделей
- Детальная статистика с графиками
- **Новое:** Dark Mode (🌙/☀️)

### [UTILS] Утилиты

**init_db.py**
- Создаёт базовые таблицы
- Добавляет записи для всех пользователей OpenWebUI

**migrate_to_cost_based.py** (один раз)
- Миграция с token-based (v1-v2) на cost-based (v3)
- Создаёт model_pricing таблицу
- Конвертирует токены в USD бюджеты

**update_model_pricing_2025.py**
- Обновляет цены моделей до актуальных (декабрь 2025)
- Создаёт резервные копии
- 20+ актуальных моделей (GPT-5.1, Claude 4, DeepSeek-R1, Gemini 3)

**service.sh**
- Управление Backend API как systemd сервисом
- Команды: install, start, stop, restart, status, logs

**watch_logs.sh** (опционально)
- Мониторинг логов OpenWebUI для отладки

### [DOCS] Документация

**README.md** - Главный документ
- Архитектура системы
- Установка и настройка
- API reference
- Схема БД
- Примеры использования

**CHANGELOG.md** - История версий
- v3.0.0: Cost-based система
- v2.0.0: Model-specific limits
- v1.0.0: Базовая система

**NGINX_SETUP.md**
- Настройка nginx reverse proxy
- Проксирование /budget/ → Frontend
- Проксирование /tb-api/ → Backend API
- Troubleshooting

**PRICING_UPDATE_2025.md**
- Подробная сводка обновления цен
- Список всех моделей и их цен
- Инструкции по обновлению

## Быстрый старт

```bash
# 1. Запустить Backend API
./service.sh start

# 2. Запустить Frontend
cd frontend && npm run dev -- --host

# 3. Открыть в браузере
https://llm.krit.pro/budget/

# 4. Обновить Filter Function в OpenWebUI
# Admin Panel → Functions → Token Budget Filter
# Вставить код из token_budget_filter.py
```

## Полезные команды

```bash
# Просмотр статуса
./service.sh status

# Просмотр логов Backend
./service.sh logs

# Просмотр логов Frontend
tail -f /tmp/frontend-new.log

# Обновление цен моделей
python3 update_model_pricing_2025.py

# Проверка БД
sqlite3 /opt/open-webui/.../webui.db "SELECT * FROM model_pricing WHERE is_active=1 ORDER BY priority DESC;"
```

## Размер проекта

```
Frontend:  ~500 строк TypeScript/React
Backend:   ~800 строк Python
Filter:    ~365 строк Python
Docs:      ~1000 строк Markdown
Total:     ~2665 строк кода + документации
```

---

**Дата:** 6 декабря 2025  
**Версия:** 3.0.0 (Cost-based budgeting + Dark Mode)  
**Статус:** Production Ready ✅

## 🎨 Новое в v3.0.0

- **Cost-based система**: Бюджеты в USD вместо токенов
- **Актуальные цены 2025**: GPT-5.1, Claude 4, DeepSeek-R1, Gemini 3
- **Dark Mode**: Полная поддержка тёмной темы 🌙
- **Исправлены критические баги**: Приоритеты, блокировка, API пути
- **Nginx интеграция**: https://llm.krit.pro/budget/

