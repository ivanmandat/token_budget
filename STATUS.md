# Status: Все работы завершены

## [+] ГОТОВО К ТЕСТИРОВАНИЮ

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  TOKEN BUDGET SYSTEM v2.0.0
  Система лимитов с поддержкой разных моделей
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[✓] OpenWebUI                 --> http://localhost:8085
                                  https://llm.krit.pro (работает, SSL warning)
                                  
[✓] Backend API               --> http://localhost:8000
                                  Запущен как systemd сервис
                                  
[✓] Filter Function v2.0.0    --> Код готов, нужен импорт через UI
                                  
[✓] База данных               --> 4 таблицы + 9 правил лимитов
```

## [!] ПОСЛЕДНИЙ ШАГ - ИМПОРТ FILTER FUNCTION

Filter Function был удалён из БД (чтобы OpenWebUI не зависал).
Теперь нужно импортировать обновлённую версию через веб-интерфейс:

```
[1] Откройте https://llm.krit.pro (игнорируйте SSL warning)
    или http://localhost:8085

[2] Войдите как администратор

[3] Admin Panel → Functions

[4] Нажмите "Import"

[5] Выберите файл:
    /home/krit/project_workspace/token_budget/token_budget_filter.py

[6] После импорта:
    [x] Включите функцию (переключатель)
    [x] Сделайте глобальной (... → Global)

[7] ГОТОВО!
```

## [*] Что нового в v2.0.0

### Лимиты по моделям

Теперь можно настраивать разные лимиты для разных моделей:

| Модель         | Лимит      | Зачем                          |
|----------------|------------|--------------------------------|
| gpt-4*, gpt-5* | 500K       | Дорогие API - строгий лимит    |
| deepseek-*     | 2M         | Дешевле GPT - мягче лимит      |
| ollama/*       | БЕЗЛИМИТ   | Локальные модели - не тратят $ |
| */llama*       | БЕЗЛИМИТ   | Все Llama - не тратят $        |
| gemini-*       | 1.5M       | Google Gemini                  |
| *              | 1M         | Дефолт для остальных           |

### Новые API Endpoints

```
[GET]  /api/model-limits                  --> Список правил
[POST] /api/model-limits                  --> Создать правило  
[PUT]  /api/model-limits/{id}             --> Обновить правило
[DELETE] /api/model-limits/{id}           --> Удалить правило
[GET]  /api/model-limits/stats/by-model   --> Статистика по моделям
```

## [?] Примеры использования

### Тест 1: Дорогая модель (GPT-5)

```
Отправьте запрос к gpt-5.1-chat-latest

Ожидаемое поведение:
  [-] Filter Function проверит лимит 500K токенов
  [-] В логах: "Using model limit 500,000 for gpt-5.1-chat-latest"
  [-] При превышении → блокировка с сообщением о лимите
```

### Тест 2: Локальная модель (Ollama)

```
Если есть ollama/llama3, отправьте запрос к ней

Ожидаемое поведение:
  [-] Filter Function увидит безлимит (NULL)
  [-] В логах: "Model ollama/llama3 has unlimited tokens"
  [-] Запрос пройдёт БЕЗ проверки лимита
```

### Тест 3: API управление

```bash
# Список правил
curl http://localhost:8000/api/model-limits/ | jq length
# Ожидается: 9

# Создать новое правило
curl -X POST http://localhost:8000/api/model-limits/ \
  -H "Content-Type: application/json" \
  -d '{
    "model_pattern": "test-*",
    "monthly_limit": 100000,
    "description": "Тестовое правило",
    "priority": 50
  }' | jq .

# Проверить что создалось
curl http://localhost:8000/api/model-limits/ | jq length
# Ожидается: 10
```

## [DB] Проверка базы данных

```bash
# Просмотр правил
python3 migrate_model_limits.py show

# Или через SQL
sqlite3 /opt/open-webui/.../webui.db \
  "SELECT model_pattern, monthly_limit, description 
   FROM model_limits 
   WHERE is_active = 1 
   ORDER BY priority;"
```

## [~] Управление

### Изменить лимит модели

**Через API:**
```bash
curl -X PUT http://localhost:8000/api/model-limits/1 \
  -H "Content-Type: application/json" \
  -d '{"monthly_limit": 750000}'
```

**Через SQL:**
```bash
sqlite3 /opt/open-webui/.../webui.db \
  "UPDATE model_limits SET monthly_limit = 750000 WHERE id = 1;"

# Перезапустить OpenWebUI
sudo systemctl restart open-webui
```

### Добавить безлимитную модель

```bash
curl -X POST http://localhost:8000/api/model-limits/ \
  -H "Content-Type: application/json" \
  -d '{
    "model_pattern": "local/*",
    "monthly_limit": null,
    "description": "Все локальные модели",
    "priority": 45
  }'
```

## [#] Файлы проекта

```
token_budget/
├── token_budget_filter.py           # ⭐ v2.0.0 - импортировать через UI
├── migrate_model_limits.py          # Миграция + просмотр правил
├── init_db.py                       # Инициализация базовых таблиц
├── service.sh                       # Управление Backend сервисом
├── backend/                         # Backend API v2.0.0
│   ├── main.py                      # +model_limits router
│   ├── models.py                    # +ModelLimit models
│   └── api/
│       ├── model_limits.py          # ⭐ NEW: Model limits API
│       ├── users_simple.py
│       └── config.py
├── README.md                        # Обновлённая документация
├── FINAL_STATUS.md                  # Инструкция импорта
├── MODEL_LIMITS_DESIGN.md           # Дизайн решения
└── TEST_MODEL_LIMITS.md             # Как тестировать
```

## [@] Следующие шаги

```
[1] Импортировать Filter Function v2.0.0 через Admin Panel
[2] Протестировать с разными моделями
[3] Проверить логи и статистику
[4] (Опционально) Добавить Frontend UI для управления правилами
```

## [i] Troubleshooting

### OpenWebUI не отвечает

```bash
# Проверить статус
systemctl status open-webui

# Перезапустить
sudo systemctl restart open-webui

# Логи
tail -f /var/log/open-webui/open-webui.log
```

### Backend API не работает

```bash
# Статус сервиса
./service.sh status

# Перезапуск
./service.sh restart

# Логи
./service.sh logs
```

### Filter Function не загружается

```
[1] Удалить через Admin Panel → Functions
[2] Импортировать заново
[3] Включить + сделать Global
[4] Проверить логи
```

---

**ВСЁ ГОТОВО! Осталось только импортировать Filter Function через UI** 🚀

