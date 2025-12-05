# Тестирование лимитов по моделям

## [*] Что реализовано

```
[+] Таблица model_limits создана
[+] Дефолтные правила добавлены (9 правил)
[+] Filter Function обновлён (версия 2.0.0)
[+] Функции match_model_pattern() и get_effective_limit()
[+] OpenWebUI перезапущен
```

## [DB] Правила лимитов

```
Pattern                 Limit           Description
---------------------------------------------------------
gpt-4*                  500,000         Строгий лимит
gpt-5*                  500,000         Строгий лимит  
gpt-*                   1,000,000       Остальные GPT
deepseek-*              2,000,000       Дешевле GPT
claude-*                1,000,000       Claude модели
ollama/*                БЕЗЛИМИТ        Локальные модели
*/llama*                БЕЗЛИМИТ        Все Llama
gemini-*                1,500,000       Google Gemini
*                       1,000,000       Дефолт
```

## [?] Как это работает

### Логика определения лимита

```
1. Пользователь делает запрос к модели "gpt-5.1-chat-latest"

2. Filter Function в inlet():
   - Извлекает model_name = "gpt-5.1-chat-latest"
   - Вызывает get_effective_limit(user_id, model_name)
   
3. get_effective_limit():
   - Вызывает get_model_limit("gpt-5.1-chat-latest")
   - Ищет совпадение в model_limits по приоритету:
     * gpt-4* --> НЕ совпадает
     * gpt-5* --> СОВПАДАЕТ! limit = 500,000
   - Возвращает limit=500,000, source='model'

4. inlet() проверяет:
   - Если current + estimated > 500,000 --> БЛОКИРУЕТ
   - Иначе --> РАЗРЕШАЕТ

5. Пользователь делает запрос к "ollama/llama3":
   - get_model_limit("ollama/llama3")
   - Паттерн "ollama/*" совпадает --> limit = NULL
   - inlet() видит limit = None --> БЕЗЛИМИТ, пропускает!
```

### Примеры совпадения паттернов

```python
match_model_pattern("gpt-4", "gpt-4*")           # True
match_model_pattern("gpt-4-turbo", "gpt-4*")     # True
match_model_pattern("gpt-5.1-chat", "gpt-5*")    # True
match_model_pattern("deepseek-coder", "deepseek-*") # True
match_model_pattern("ollama/llama3", "ollama/*") # True
match_model_pattern("anything/llama2", "*/llama*") # True
match_model_pattern("claude-3", "claude-*")      # True
match_model_pattern("random-model", "*")         # True (catch-all)
```

## [>] Тестирование

### 1. Проверка правил в БД

```bash
python3 migrate_model_limits.py show
```

### 2. Тест с дорогой моделью (GPT-5)

Сделайте запрос в чат используя модель `gpt-5.1-chat-latest`:

```
Ожидаемое поведение:
- Лимит: 500,000 токенов/месяц
- В логах: "Using model limit 500,000 for gpt-5.1-chat-latest"
- При превышении: блокировка с сообщением о лимите модели
```

Проверка логов:

```bash
tail -f /var/log/open-webui/open-webui.log | grep token_budget
```

### 3. Тест с локальной моделью (если есть)

Если у вас настроен Ollama, попробуйте модель `ollama/llama3`:

```
Ожидаемое поведение:
- Лимит: БЕЗЛИМИТНЫЙ (NULL)
- В логах: "Model ollama/llama3 has unlimited tokens"
- Запросы проходят БЕЗ проверки лимита
```

### 4. Просмотр статистики по моделям

```bash
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT model_name, 
          COUNT(*) as requests, 
          SUM(tokens_used) as total_tokens 
   FROM token_usage 
   GROUP BY model_name 
   ORDER BY total_tokens DESC;"
```

## [i] Логи для проверки

После запроса смотрите логи:

```bash
# Логи Filter Function
tail -50 /var/log/open-webui/open-webui.log | grep token_budget

# Ожидаемые сообщения:
# INFO | function_token_budget_filter:get_model_limit: Model gpt-5.1-chat-latest matched pattern 'gpt-5*': limit=500000
# INFO | function_token_budget_filter:inlet: User xxx using gpt-5.1-chat-latest: 0/500,000 tokens, request approved (source: model)
```

## [!] Если что-то не работает

### Проблема: Filter Function не загружен

```bash
# Проверить загрузку
journalctl -u open-webui --since "5 minutes ago" | grep "Loaded module.*token_budget"

# Если не видно --> переимпортировать через UI
```

### Проблема: Лимиты не применяются

```bash
# Проверить таблицу
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT * FROM model_limits WHERE is_active = 1;"

# Проверить версию Filter Function
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT meta FROM function WHERE id LIKE '%token_budget%';" | grep version
# Должно быть: version: 2.0.0
```

### Проблема: Ошибки в логах

```bash
# Полные логи с ошибками
tail -100 /var/log/open-webui/open-webui.log | grep -E "(ERROR|WARNING).*token"
```

## [+] Следующие шаги (опционально)

Если базовая функциональность работает, можно добавить:

```
[ ] Персональные лимиты (user_model_limits)
[ ] API endpoints для управления
[ ] Frontend UI для настройки правил
[ ] Статистика по моделям в веб-интерфейсе
```

## [@] Итог Фазы 1

```
[+] База данных: model_limits создана
[+] Дефолтные правила: 9 паттернов настроено
[+] Filter Function: обновлён до v2.0.0
[+] Логика: get_effective_limit() с поддержкой wildcards
[+] Обратная совместимость: старый код работает
```

**Готово к продакшену!** Теперь можно:
- Настраивать лимиты через SQL
- Тестировать с разными моделями
- Мониторить через логи

Для управления через веб-интерфейс нужна Фаза 2 (Backend API).

