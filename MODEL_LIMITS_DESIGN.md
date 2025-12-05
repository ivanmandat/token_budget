# Дизайн: Лимиты по моделям

## [*] Концепция

Система должна поддерживать гибкую настройку лимитов токенов в зависимости от модели LLM:

```
[+] GPT-4, GPT-5        --> Строгий лимит (дорогие API)
[+] DeepSeek, Claude    --> Средний лимит (дешевле)
[+] Локальные модели    --> Безлимит (свои ресурсы)
[+] Персональные лимиты --> Индивидуально для пользователя + модели
```

## [DB] Изменения в базе данных

### Новая таблица: model_limits

```sql
CREATE TABLE IF NOT EXISTS model_limits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_pattern TEXT NOT NULL,              -- Паттерн модели (gpt-*, deepseek-*, ollama/*)
    monthly_limit BIGINT,                     -- NULL = безлимит
    description TEXT,                         -- Описание правила
    priority INTEGER DEFAULT 100,             -- Приоритет (меньше = выше)
    is_active BOOLEAN DEFAULT 1,              -- Активно ли правило
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(model_pattern)
);

-- Индекс для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_model_limits_pattern 
ON model_limits(model_pattern, is_active);
```

### Новая таблица: user_model_limits (опционально)

```sql
CREATE TABLE IF NOT EXISTS user_model_limits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    model_pattern TEXT NOT NULL,
    monthly_limit BIGINT,                     -- NULL = безлимит
    current_month_tokens BIGINT DEFAULT 0,
    reset_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, model_pattern)
);

CREATE INDEX IF NOT EXISTS idx_user_model_limits 
ON user_model_limits(user_id, model_pattern);
```

### Обновление token_usage

Таблица уже поддерживает `model_name` - ничего менять не нужно!

## [>] Логика работы

### 1. Определение лимита (приоритет)

```python
def get_effective_limit(user_id: str, model_name: str) -> int | None:
    """
    Возвращает эффективный лимит для пользователя и модели.
    NULL = безлимит
    
    Приоритет:
    1. user_model_limits (персональный лимит для модели)
    2. model_limits (общий лимит для модели)
    3. token_limits (общий лимит пользователя)
    """
    
    # 1. Проверяем персональный лимит user + model
    personal_limit = get_user_model_limit(user_id, model_name)
    if personal_limit is not None:
        return personal_limit
    
    # 2. Проверяем общий лимит модели
    model_limit = get_model_limit(model_name)
    if model_limit is not None:
        return model_limit
    
    # 3. Возвращаем общий лимит пользователя
    return get_user_limit(user_id)
```

### 2. Паттерны моделей

Поддержка wildcards для гибкости:

```python
model_patterns = {
    "gpt-4*": 500000,        # Все GPT-4 модели
    "gpt-5*": 1000000,       # Все GPT-5 модели
    "deepseek-*": 2000000,   # Все DeepSeek модели
    "ollama/*": None,        # Локальные модели - безлимит
    "*/llama*": None,        # Все llama модели - безлимит
    "*": 1000000,            # Дефолт для остальных
}
```

### 3. Подсчёт использования

```python
def track_usage(user_id: str, model_name: str, tokens: int):
    """
    Записывает использование и обновляет счётчики:
    - token_usage (детальная история)
    - user_model_limits (счётчик для user+model если есть)
    - token_limits (общий счётчик пользователя)
    """
    
    # 1. Записываем в историю
    insert_token_usage(user_id, model_name, tokens)
    
    # 2. Обновляем user_model_limits если есть правило
    if has_user_model_limit(user_id, model_name):
        update_user_model_counter(user_id, model_name, tokens)
    
    # 3. Всегда обновляем общий счётчик пользователя
    update_user_counter(user_id, tokens)
```

## [#] Примеры конфигураций

### Пример 1: Строгие лимиты для платных API

```sql
-- GPT модели - строгий лимит
INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
VALUES ('gpt-*', 500000, 'Все GPT модели через OpenAI API', 10);

-- DeepSeek - более мягкий лимит
INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
VALUES ('deepseek-*', 2000000, 'DeepSeek модели (дешевле)', 20);

-- Локальные модели - безлимит
INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
VALUES ('ollama/*', NULL, 'Локальные Ollama модели', 30);

-- Остальные модели - средний лимит
INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
VALUES ('*', 1000000, 'Дефолт для всех остальных моделей', 999);
```

### Пример 2: Персональные лимиты

```sql
-- Пользователь admin может больше использовать GPT-4
INSERT INTO user_model_limits (user_id, model_pattern, monthly_limit, reset_date)
VALUES ('admin-user-id', 'gpt-4*', 5000000, '2025-01-01');

-- Пользователь test вообще не может использовать дорогие модели
INSERT INTO user_model_limits (user_id, model_pattern, monthly_limit, reset_date)
VALUES ('test-user-id', 'gpt-*', 0, '2025-01-01');

-- Но может без лимитов использовать локальные
INSERT INTO user_model_limits (user_id, model_pattern, monthly_limit, reset_date)
VALUES ('test-user-id', 'ollama/*', NULL, '2025-01-01');
```

## [?] API Endpoints

### Управление лимитами моделей

```python
# Получить все правила лимитов моделей
GET /api/model-limits
Response: [
  {
    "id": 1,
    "model_pattern": "gpt-*",
    "monthly_limit": 500000,
    "description": "GPT модели",
    "priority": 10,
    "is_active": true
  },
  ...
]

# Создать правило
POST /api/model-limits
Body: {
  "model_pattern": "claude-*",
  "monthly_limit": 1000000,
  "description": "Claude модели",
  "priority": 15
}

# Обновить правило
PUT /api/model-limits/{id}
Body: {
  "monthly_limit": 2000000,
  "is_active": true
}

# Удалить правило
DELETE /api/model-limits/{id}
```

### Персональные лимиты

```python
# Получить лимиты пользователя для разных моделей
GET /api/users/{user_id}/model-limits
Response: [
  {
    "model_pattern": "gpt-4*",
    "monthly_limit": 5000000,
    "current_month_tokens": 123456,
    "reset_date": "2025-01-01"
  },
  ...
]

# Установить персональный лимит
PUT /api/users/{user_id}/model-limits
Body: {
  "model_pattern": "gpt-*",
  "monthly_limit": 2000000
}
```

## [i] Преимущества решения

```
[+] Гибкость         --> Можно настроить любую комбинацию
[+] Приоритеты       --> Персональные лимиты > модельные > общие
[+] Wildcards        --> gpt-*, ollama/*, * и т.д.
[+] Безлимит         --> NULL для неограниченного использования
[+] Обратная совместимость --> Старая логика продолжит работать
[+] Детальная статистика   --> Видно использование по моделям
```

## [!] Миграция

Для существующих пользователей:

```sql
-- 1. Создаём таблицы
-- 2. Устанавливаем дефолтные правила
INSERT INTO model_limits (model_pattern, monthly_limit, description, priority)
VALUES ('*', 1000000, 'Дефолтный лимит (миграция)', 999);

-- 3. Существующие пользователи продолжают работать с token_limits
-- 4. Новая логика включается автоматически
```

## [~] Фазы внедрения

### Фаза 1: База данных (просто)
- Создать таблицы model_limits и user_model_limits
- Добавить дефолтные правила

### Фаза 2: Filter Function (средне)
- Обновить логику get_user_limit() 
- Добавить get_effective_limit()
- Добавить match_model_pattern()

### Фаза 3: Backend API (средне)
- Добавить endpoints для model_limits
- Добавить endpoints для user_model_limits
- Обновить статистику

### Фаза 4: Frontend (сложно)
- Добавить страницу "Model Limits"
- Добавить UI для персональных лимитов
- Обновить графики статистики

## [@] Совместимость

```
[+] Обратная совместимость --> 100%
[+] Постепенное внедрение   --> По фазам
[+] Без breaking changes    --> Старый код работает
```

Если не настроены model_limits - система работает как раньше!

