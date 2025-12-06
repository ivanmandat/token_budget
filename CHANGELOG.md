# История изменений Token Budget System

## [3.0.0] - 2025-12-06

### Переход на cost-based систему + Dark Mode

Система полностью переработана с подсчёта токенов на учёт стоимости в USD.
Добавлена поддержка тёмной темы для всех компонентов интерфейса.

### Добавлено
- **Cost-based бюджетирование**: Лимиты теперь в USD вместо токенов
- **model_pricing таблица**: Индивидуальные цены для каждой модели
- **Раздельный учёт токенов**: input_tokens и output_tokens с разными ценами
- **Актуальные цены моделей (декабрь 2025)**:
  - GPT-5.1, GPT-5, GPT-5-mini, GPT-5-nano
  - Claude Opus 4.1, Sonnet 4, 3.5 Sonnet, Haiku
  - DeepSeek-R1, DeepSeek-Chat
  - Gemini 3.0 Pro, 2.5 Pro, Flash, Flash-Lite
- **update_model_pricing_2025.py**: Скрипт автоматического обновления цен
- **migrate_to_cost_based.py**: Миграция с token-based на cost-based
- **Статистика по моделям**: Детальная разбивка использования по моделям
- **Количество запросов**: Отслеживание числа запросов к каждой модели
- **Dark Mode**: Полная поддержка тёмной темы
  - Переключатель 🌙/☀️ в шапке
  - Адаптация всех таблиц, графиков, форм
  - Сохранение выбора в localStorage
  - Автоопределение системной темы
  - Плавные переходы между темами

### Исправлено
- **Критический баг приоритетов**: Паттерн `*` (priority=1) проверялся первым
  - Filter Function: `ORDER BY priority ASC` → `ORDER BY priority DESC`
  - Frontend: Сортировка от 100 вниз к 1
- **Критический баг блокировки**: Система не блокировала запросы при превышении бюджета
  - Проверка `"budget exceeded"` не находила русский текст "бюджет превышен"
  - Добавлена проверка обоих вариантов
- **Улучшенные сообщения об ошибках**: Рекомендации по бесплатным и дешёвым моделям
- **API пути**: Исправлены дублирующиеся `/api/` в запросах
- **UI в тёмной теме**: Паттерны моделей, приоритеты, описания теперь контрастны и читаемы

### Изменено
- **token_limits таблица**:
  - `monthly_limit` (BIGINT) → `monthly_budget` (REAL USD)
  - `current_month_tokens` (BIGINT) → `current_month_spent` (REAL USD)
- **token_usage таблица**:
  - `tokens_used` (INTEGER) → `input_tokens`, `output_tokens` (INTEGER)
  - Добавлено `cost_usd` (REAL)
- **token_budget_config**:
  - `default_monthly_limit` → `default_monthly_budget` (USD)
- **API endpoints**:
  - `/api/model-limits` → `/api/model-pricing`
  - Все endpoints теперь работают с USD вместо токенов
- **Frontend**:
  - Отображение бюджетов и расходов в USD
  - Таблица цен моделей с input/output ценами
  - Статистика использования по моделям с количеством запросов
  - Графики расходов в USD

### Удалено
- **model_limits таблица**: Заменена на model_pricing
- Старые token-based лимиты и расчёты

---

## [2.0.0] - 2025-12-04

### Добавлено
- **Лимиты по моделям**: Индивидуальные лимиты для GPT, DeepSeek, Ollama
- **model_limits таблица**: Правила с wildcards и приоритетами
- **Безлимитные локальные модели**: ollama/*, local/*
- **API для управления лимитами моделей**: GET/POST/PUT/DELETE /api/model-limits
- **Frontend панель управления лимитами**: Добавление и редактирование правил
- **migrate_model_limits.py**: Скрипт миграции и дефолтных правил
- **Статистика по моделям**: Агрегированная статистика использования

### Изменено
- Filter Function v2.0.0: Добавлена проверка model_limits
- Backend API: Новые endpoints для управления лимитами моделей
- Frontend: Новый компонент ModelLimitsPanel

---

## [1.0.0] - 2025-11-29

### Начальный релиз

- Filter Function для подсчёта токенов в OpenWebUI
- Backend API (FastAPI) для управления лимитами
- Frontend (React + TypeScript + Vite) для администрирования
- Месячные лимиты токенов для пользователей
- Автоматический сброс счётчиков
- Синхронизация пользователей из OpenWebUI
- Детальная статистика использования
- Настраиваемый дефолтный лимит
- systemd service для Backend API

---

## Миграции

### Token-based (v1.0, v2.0) → Cost-based (v3.0)

```bash
# 1. Создать резервную копию БД
cp webui.db webui.db.backup

# 2. Применить миграцию
python3 migrate_to_cost_based.py

# 3. Обновить цены моделей
python3 update_model_pricing_2025.py

# 4. Перезапустить Backend API
./service.sh restart

# 5. Обновить Filter Function в OpenWebUI Admin Panel
```

### Обновление цен (в рамках v3.0)

```bash
# Обновить цены до актуальных (декабрь 2025)
python3 update_model_pricing_2025.py

# Перезапустить Backend API
./service.sh restart
```

---

## Roadmap

### v3.1.0 (планируется)
- [ ] Уведомления при превышении порога бюджета
- [ ] Экспорт статистики в CSV/JSON
- [ ] Webhook при достижении лимита
- [ ] Множественные периоды бюджетирования (неделя, квартал)

### v3.2.0 (планируется)
- [ ] Групповые бюджеты (departments, teams)
- [ ] Role-based access control для Frontend
- [ ] Прогнозирование расходов на основе истории
- [ ] Alerts и автоматическое масштабирование лимитов

