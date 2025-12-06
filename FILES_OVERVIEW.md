# Описание файлов проекта

## 🎯 Рабочие компоненты

### token_budget_filter.py
**Filter Function v3.0.0 для OpenWebUI**
- Перехватывает запросы к LLM
- Считает токены (input/output отдельно)
- Вычисляет стоимость по ценам модели
- Проверяет месячный бюджет пользователя
- Записывает статистику в БД
- **Установка:** Admin Panel → Functions → Import

### backend/
**Backend API (FastAPI) на порту 8000**
- REST API для управления бюджетами и ценами
- Прямое подключение к БД OpenWebUI
- Endpoints: /users, /config, /model-pricing, /sync
- **Запуск:** `./service.sh start`

### frontend/
**Frontend (React + Vite) на порту 3000**
- Веб-интерфейс управления
- Доступен: https://llm.krit.pro/budget/
- Управление бюджетами пользователей
- Управление ценами моделей
- Статистика с графиками
- Dark Mode поддержка
- **Запуск:** `cd frontend && npm run dev -- --host`

### token-budget-api.service
**Systemd unit для Backend API**
- Автоматический запуск при старте системы
- Автоматический рестарт при падении
- **Установка:** `./service.sh install`

---

## 🛠 Утилиты

### service.sh
**Скрипт управления Backend API**
- `./service.sh install` - установить как systemd сервис
- `./service.sh start` - запустить
- `./service.sh stop` - остановить
- `./service.sh restart` - перезапустить
- `./service.sh status` - статус
- `./service.sh logs` - просмотр логов

### init_db.py
**Инициализация базы данных**
- Создаёт таблицы: token_limits, token_usage, token_budget_config, model_pricing
- Добавляет записи для всех пользователей OpenWebUI
- Устанавливает дефолтный бюджет $2.00
- **Использование:** `python3 init_db.py`

### migrate_to_cost_based.py
**Миграция token-based → cost-based** (выполняется один раз)
- Создаёт резервные копии
- Конвертирует monthly_limit → monthly_budget (USD)
- Создаёт таблицу model_pricing
- Обновляет token_usage для хранения стоимости
- **Использование:** `python3 migrate_to_cost_based.py`

### update_model_pricing_2025.py
**Обновление цен моделей (декабрь 2025)**
- Создаёт резервную копию текущих цен
- Удаляет устаревшие записи
- Добавляет 20+ актуальных моделей:
  - GPT-5.1, GPT-5, GPT-5-mini, GPT-5-nano
  - Claude Opus 4.1, Sonnet 4, 3.5 Sonnet, Haiku
  - DeepSeek-R1, DeepSeek-Chat
  - Gemini 3.0 Pro, 2.5 Pro, Flash, Flash-Lite
- **Использование:** `python3 update_model_pricing_2025.py`
- **После:** `./service.sh restart`

### watch_logs.sh
**Мониторинг логов OpenWebUI**
- Фильтрует логи по ключевым словам
- Полезно для отладки Filter Function
- **Использование:** `./watch_logs.sh` или `bash watch_logs.sh`

---

## 📚 Документация

### README.md
**Главная документация проекта**
- Возможности системы
- Архитектура (Filter + Backend + Frontend)
- Установка и настройка
- API reference
- Схема БД (таблицы, поля)
- Примеры использования
- Troubleshooting

### CHANGELOG.md
**История изменений по версиям**
- v3.0.0 (2025-12-05): Cost-based система
- v2.0.0 (2025-12-04): Model-specific limits
- v1.0.0 (2025-11-29): Начальный релиз
- Roadmap будущих версий

### NGINX_SETUP.md
**Настройка Nginx reverse proxy**
- Конфигурация location /budget/
- Конфигурация location /tb-api/
- Проверка и troubleshooting
- Альтернативные варианты доступа

### PRICING_UPDATE_2025.md
**Сводка обновления цен моделей**
- Таблицы цен по провайдерам
- Инструкции по проверке обновления
- Как откатить изменения
- Как обновлять цены в будущем

### PROJECT_STRUCTURE.md
**Структура проекта** (этот файл)
- Дерево файлов и папок
- Краткое описание компонентов
- Быстрый старт
- Полезные команды

---

## 🔑 Ключевые файлы для деплоя

**Минимальный набор для развертывания:**
1. `token_budget_filter.py` - установить в OpenWebUI
2. `backend/` - запустить как сервис
3. `frontend/` - собрать и запустить
4. `token-budget-api.service` - для systemd
5. `README.md` - инструкции

**Опционально:**
- Миграционные скрипты (если обновляете с v1/v2)
- Утилиты для обновления цен
- Дополнительная документация

---

## 📊 Статистика

```
Основной код:         4 файла   (~2000 строк)
Утилиты:              5 файлов  (~500 строк)
Документация:         5 файлов  (~2000 строк)
Конфигурация:         2 файла   (~50 строк)
```

**Всего:** 16 файлов + 2 директории (backend, frontend)

---

**Обновлено:** 6 декабря 2025  
**Статус:** Очищено от временных файлов ✅

