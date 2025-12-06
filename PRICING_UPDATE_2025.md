# Обновление цен моделей (декабрь 2025)

## Что было сделано

### 1. Обновлены цены в базе данных

Скрипт `update_model_pricing_2025.py` обновил цены для 20+ моделей:

#### OpenAI (GPT)
| Модель | Input ($/1M) | Output ($/1M) | Описание |
|--------|--------------|---------------|----------|
| gpt-5.1* | $3.00 | $12.00 | Новейшая флагманская модель |
| gpt-5 | $1.25 | $10.00 | Флагман OpenAI |
| gpt-5-mini* | $0.25 | $2.00 | Для простых задач |
| gpt-5-nano* | $0.05 | $0.40 | Ультра-дешевая для батчинга |
| gpt-4o | $2.50 | $10.00 | Предыдущее поколение |
| gpt-4o-mini* | $0.15 | $0.60 | Экономичный вариант |

#### Anthropic (Claude)
| Модель | Input ($/1M) | Output ($/1M) | Описание |
|--------|--------------|---------------|----------|
| claude-opus-4.1* | $15.00 | $75.00 | Максимальное качество |
| claude-sonnet-4* | $3.00 | $15.00 | Сбалансированная (1M контекст) |
| claude-3.5-sonnet* | $3.00 | $15.00 | Предыдущее поколение |
| claude-3-haiku* | $0.25 | $1.25 | Быстрая и доступная |

#### DeepSeek
| Модель | Input ($/1M) | Output ($/1M) | Описание |
|--------|--------------|---------------|----------|
| deepseek-r1* | $0.55 | $2.19 | Лучшая цена для reasoning |
| deepseek-chat* | $0.27 | $1.10 | Ультра-доступная |
| deepseek* | $0.27 | $1.10 | Общий паттерн |

#### Google (Gemini)
| Модель | Input ($/1M) | Output ($/1M) | Описание |
|--------|--------------|---------------|----------|
| gemini-3.0-pro* | $5.00 | $25.00 | Новейший флагман (512K контекст) |
| gemini-2.5-pro* | $3.00 | $15.00 | Reasoning (1M контекст) |
| gemini-2.5-flash | $0.30 | $2.50 | Быстрая и сбалансированная |
| gemini-2.5-flash-lite* | $0.10 | $0.40 | Супер-быстрая и дешевая |
| gemini* | $0.30 | $2.50 | Старые версии |

#### Дефолт
| Модель | Input ($/1M) | Output ($/1M) | Описание |
|--------|--------------|---------------|----------|
| * | $1.00 | $3.00 | Для неизвестных моделей |

### 2. Обновлена документация

- `README.md`: Обновлены примеры API, таблицы БД, секция управления ценами
- `CHANGELOG.md`: Добавлена история изменений v3.0.0
- `PRICING_UPDATE_2025.md`: Этот файл со сводкой обновления

## Как использовать

### Проверка обновлённых цен

**1. Через API:**
```bash
curl http://localhost:8000/api/model-pricing | jq .
```

**2. Через Frontend:**
- Откройте http://localhost:3001/
- Нажмите "Цены моделей"
- Увидите актуальные цены на декабрь 2025

**3. Через БД напрямую:**
```bash
sqlite3 /opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db \
  "SELECT model_pattern, input_price_per_1m, output_price_per_1m, priority, description 
   FROM model_pricing 
   WHERE is_active = 1 
   ORDER BY priority DESC;"
```

### Filter Function автоматически использует новые цены

Filter Function (`token_budget_filter.py` v3.0.0) автоматически читает цены из БД при каждом запросе, поэтому **никакого обновления не требуется**.

Но если хотите убедиться, проверьте логи:

```bash
journalctl -u open-webui -f --since "5 minutes ago" | grep -E "(Token|Budget|Cost|Model|pricing)"
```

### Если нужно откатить изменения

Скрипт создал резервную копию:

```bash
# Посмотреть список резервных копий
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT name FROM sqlite_master 
   WHERE type='table' AND name LIKE 'model_pricing_backup_%';"

# Восстановить из резервной копии (пример)
sqlite3 /opt/open-webui/.../webui.db <<EOF
DELETE FROM model_pricing;
INSERT INTO model_pricing SELECT * FROM model_pricing_backup_20251206_001604;
EOF

# Перезапустить Backend API
./service.sh restart
```

## Обновление цен в будущем

Когда выходят новые модели или меняются цены:

### Вариант 1: Через Frontend
1. Откройте http://localhost:3001/
2. Нажмите "Цены моделей"
3. Нажмите "+ Добавить правило"
4. Заполните поля и сохраните

### Вариант 2: Через API
```bash
curl -X POST http://localhost:8000/api/model-pricing \
  -H "Content-Type: application/json" \
  -d '{
    "model_pattern": "gpt-6*",
    "input_price_per_1m": 5.00,
    "output_price_per_1m": 20.00,
    "description": "GPT-6 - Future model",
    "priority": 110
  }'
```

### Вариант 3: Создать новый скрипт обновления
```python
# update_model_pricing_2026.py
PRICING_2026 = [
    {
        "model_pattern": "gpt-6*",
        "input_price": 5.00,
        "output_price": 20.00,
        "priority": 110,
        "description": "GPT-6 - Next generation",
        "is_active": True
    },
    # ... другие модели
]
```

## Проверка работы

### Тест 1: Сделайте запрос в OpenWebUI

1. Откройте https://llm.krit.pro
2. Отправьте запрос к любой модели (например GPT-5.1)
3. Проверьте что запрос прошёл успешно

### Тест 2: Проверьте статистику

1. Откройте Frontend: http://localhost:3001/
2. Найдите своего пользователя
3. Нажмите "Статистика"
4. Убедитесь что:
   - Отображается стоимость в USD
   - Показывается разбивка по моделям
   - Количество запросов считается корректно

### Тест 3: Проверьте логи Backend

```bash
tail -f /tmp/backend-api.log
```

Должны видеть:
- Запросы к /api/model-pricing
- Успешные ответы с актуальными ценами

## Контакты и поддержка

Если возникли проблемы:

1. **Проверьте логи Backend API:**
   ```bash
   tail -100 /tmp/backend-api.log
   ```

2. **Проверьте логи OpenWebUI:**
   ```bash
   journalctl -u open-webui -n 100 --no-pager
   ```

3. **Проверьте статус Backend API:**
   ```bash
   lsof -i :8000 | grep LISTEN
   ```

4. **Перезапустите сервисы:**
   ```bash
   ./service.sh restart
   # или через systemd (если установлен)
   sudo systemctl restart token-budget-api
   ```

---

**Дата обновления:** 5 декабря 2025  
**Версия системы:** 3.0.0  
**Источник цен:** Официальные сайты OpenAI, Anthropic, DeepSeek, Google (декабрь 2025)

