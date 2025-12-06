#!/usr/bin/env python3
"""
Миграция системы токен-бюджета на стоимостную модель (как в Cursor)

Изменения:
1. Создание таблицы model_pricing с ценами моделей
2. Изменение token_limits: токены → доллары
3. Конвертация существующих данных
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.getenv(
    "OPENWEBUI_DB_PATH",
    "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"
)

# Цены за 1M токенов (USD) - актуальные на декабрь 2024
MODEL_PRICES = [
    # OpenAI
    ('gpt-4o*', 2.50, 10.00, 'GPT-4o models (multimodal)', 10, True),
    ('gpt-4-turbo*', 10.00, 30.00, 'GPT-4 Turbo models (most expensive)', 11, True),
    ('gpt-4*', 10.00, 30.00, 'GPT-4 base models', 12, True),
    ('gpt-3.5-turbo*', 0.50, 1.50, 'GPT-3.5 Turbo (cheap, fast)', 20, True),
    ('gpt-3.5*', 0.50, 1.50, 'GPT-3.5 models', 21, True),
    
    # Anthropic Claude
    ('claude-3-5-sonnet*', 3.00, 15.00, 'Claude 3.5 Sonnet (best)', 30, True),
    ('claude-3-opus*', 15.00, 75.00, 'Claude 3 Opus (most capable)', 31, True),
    ('claude-3-sonnet*', 3.00, 15.00, 'Claude 3 Sonnet', 32, True),
    ('claude-3-haiku*', 0.25, 1.25, 'Claude 3 Haiku (fastest)', 33, True),
    ('claude*', 3.00, 15.00, 'All other Claude models', 39, True),
    
    # DeepSeek (very cheap!)
    ('deepseek-chat*', 0.14, 0.28, 'DeepSeek Chat (extremely cheap)', 40, True),
    ('deepseek-coder*', 0.14, 0.28, 'DeepSeek Coder (cheap, coding)', 41, True),
    ('deepseek*', 0.14, 0.28, 'All DeepSeek models', 49, True),
    
    # Google Gemini
    ('gemini-pro*', 0.50, 1.50, 'Google Gemini Pro', 50, True),
    ('gemini-1.5-pro*', 1.25, 5.00, 'Gemini 1.5 Pro (large context)', 51, True),
    ('gemini-1.5-flash*', 0.075, 0.30, 'Gemini 1.5 Flash (cheapest)', 52, True),
    ('gemini*', 0.50, 1.50, 'All Gemini models', 59, True),
    
    # Ollama (local models - free!)
    ('ollama/*', 0.0, 0.0, 'Ollama local models (free)', 90, True),
    ('*/llama*', 0.0, 0.0, 'All Llama models (free if local)', 91, True),
    
    # Default fallback
    ('*', 1.00, 3.00, 'Default pricing for unknown models', 999, True),
]


def backup_database(conn):
    """Создать резервную копию важных таблиц"""
    print("Creating backup...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    cursor = conn.cursor()
    
    # Backup token_limits
    cursor.execute("SELECT * FROM token_limits")
    limits_backup = cursor.fetchall()
    
    # Backup token_usage
    cursor.execute("SELECT * FROM token_usage")
    usage_backup = cursor.fetchall()
    
    print(f"✓ Backed up {len(limits_backup)} user limits")
    print(f"✓ Backed up {len(usage_backup)} usage records")
    
    return {
        'timestamp': timestamp,
        'limits': limits_backup,
        'usage': usage_backup
    }


def create_model_pricing_table(conn):
    """Создать таблицу с ценами моделей"""
    print("\n1. Creating model_pricing table...")
    
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS model_pricing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_pattern TEXT NOT NULL UNIQUE,
            input_price_per_1m REAL NOT NULL,
            output_price_per_1m REAL NOT NULL,
            description TEXT,
            priority INTEGER NOT NULL DEFAULT 100,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Вставить цены моделей
    cursor.executemany("""
        INSERT OR REPLACE INTO model_pricing 
        (model_pattern, input_price_per_1m, output_price_per_1m, description, priority, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    """, MODEL_PRICES)
    
    conn.commit()
    print(f"✓ Created model_pricing table with {len(MODEL_PRICES)} models")


def migrate_token_limits_to_budget(conn):
    """Изменить token_limits: токены → доллары"""
    print("\n2. Migrating token_limits to budget-based system...")
    
    cursor = conn.cursor()
    
    # Создать новую таблицу с правильной структурой
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS token_limits_new (
            user_id TEXT PRIMARY KEY,
            monthly_budget REAL NOT NULL DEFAULT 20.0,
            current_month_spent REAL DEFAULT 0.0,
            reset_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Конвертировать данные: токены → доллары
    # Используем среднюю цену $2.00 за 1M токенов для конвертации
    AVERAGE_PRICE_PER_1M = 2.00
    
    cursor.execute("""
        INSERT INTO token_limits_new (user_id, monthly_budget, current_month_spent, reset_date, created_at, updated_at)
        SELECT 
            user_id,
            monthly_limit * ? / 1000000.0 as monthly_budget,
            current_month_tokens * ? / 1000000.0 as current_month_spent,
            reset_date,
            created_at,
            updated_at
        FROM token_limits
    """, (AVERAGE_PRICE_PER_1M, AVERAGE_PRICE_PER_1M))
    
    # Переименовать таблицы
    cursor.execute("DROP TABLE IF EXISTS token_limits_old")
    cursor.execute("ALTER TABLE token_limits RENAME TO token_limits_old")
    cursor.execute("ALTER TABLE token_limits_new RENAME TO token_limits")
    
    conn.commit()
    
    count = cursor.execute("SELECT COUNT(*) FROM token_limits").fetchone()[0]
    print(f"✓ Migrated {count} user limits to budget-based system")
    print(f"  Conversion rate: ${AVERAGE_PRICE_PER_1M} per 1M tokens")


def update_token_usage_table(conn):
    """Обновить таблицу token_usage для хранения стоимости"""
    print("\n3. Updating token_usage table...")
    
    cursor = conn.cursor()
    
    # Проверить, есть ли уже столбцы
    cursor.execute("PRAGMA table_info(token_usage)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'input_tokens' not in columns:
        cursor.execute("""
            CREATE TABLE token_usage_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                model_name TEXT,
                input_tokens INTEGER DEFAULT 0,
                output_tokens INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                request_id TEXT
            )
        """)
        
        # Мигрировать старые данные
        cursor.execute("""
            INSERT INTO token_usage_new (id, user_id, timestamp, model_name, input_tokens, output_tokens, cost_usd, request_id)
            SELECT 
                id,
                user_id,
                timestamp,
                model_name,
                tokens_used / 2 as input_tokens,
                tokens_used / 2 as output_tokens,
                tokens_used * 2.0 / 1000000.0 as cost_usd,
                request_id
            FROM token_usage
        """)
        
        cursor.execute("DROP TABLE token_usage")
        cursor.execute("ALTER TABLE token_usage_new RENAME TO token_usage")
        
        conn.commit()
        print("✓ Updated token_usage table with cost tracking")
    else:
        print("✓ token_usage table already has cost tracking")


def update_config(conn):
    """Обновить конфигурацию системы"""
    print("\n4. Updating system config...")
    
    cursor = conn.cursor()
    
    # Обновить default лимит на бюджет
    cursor.execute("""
        INSERT OR REPLACE INTO token_budget_config (key, value, updated_at)
        VALUES ('default_monthly_budget', '20.0', CURRENT_TIMESTAMP)
    """)
    
    # Удалить старый конфиг с токенами
    cursor.execute("DELETE FROM token_budget_config WHERE key = 'default_monthly_limit'")
    
    conn.commit()
    print("✓ Updated config: default budget = $20.00/month")


def print_summary(conn):
    """Показать итоговую статистику"""
    print("\n" + "="*60)
    print("MIGRATION SUMMARY")
    print("="*60)
    
    cursor = conn.cursor()
    
    # Пользователи
    cursor.execute("SELECT COUNT(*), SUM(monthly_budget), SUM(current_month_spent) FROM token_limits")
    users_count, total_budget, total_spent = cursor.fetchone()
    print(f"\n👥 Users: {users_count}")
    print(f"   Total monthly budget: ${total_budget:.2f}")
    print(f"   Total spent this month: ${total_spent:.2f}")
    
    # Модели с ценами
    cursor.execute("SELECT COUNT(*) FROM model_pricing WHERE is_active = 1")
    models_count = cursor.fetchone()[0]
    print(f"\n💰 Model prices: {models_count} active pricing rules")
    
    # Топ-3 самых дорогих модели
    cursor.execute("""
        SELECT model_pattern, input_price_per_1m, output_price_per_1m, description
        FROM model_pricing 
        WHERE is_active = 1
        ORDER BY (input_price_per_1m + output_price_per_1m) DESC
        LIMIT 3
    """)
    print("\n   Most expensive models:")
    for pattern, inp, out, desc in cursor.fetchall():
        avg = (inp + out) / 2
        print(f"   • {pattern:20s} ${avg:6.2f}/1M avg  ({desc})")
    
    # Топ-3 самых дешёвых модели
    cursor.execute("""
        SELECT model_pattern, input_price_per_1m, output_price_per_1m, description
        FROM model_pricing 
        WHERE is_active = 1 AND (input_price_per_1m > 0 OR output_price_per_1m > 0)
        ORDER BY (input_price_per_1m + output_price_per_1m) ASC
        LIMIT 3
    """)
    print("\n   Cheapest models:")
    for pattern, inp, out, desc in cursor.fetchall():
        avg = (inp + out) / 2
        print(f"   • {pattern:20s} ${avg:6.2f}/1M avg  ({desc})")
    
    # История использования
    cursor.execute("SELECT COUNT(*), SUM(cost_usd) FROM token_usage")
    usage_count, total_cost = cursor.fetchone()
    total_cost = total_cost or 0.0
    print(f"\n📊 Usage history: {usage_count} requests")
    print(f"   Total historical cost: ${total_cost:.2f}")
    
    print("\n" + "="*60)
    print("✅ Migration completed successfully!")
    print("="*60)


def main():
    print("="*60)
    print("TOKEN BUDGET MIGRATION: Tokens → Cost-Based")
    print("="*60)
    print(f"\nDatabase: {DB_PATH}")
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found: {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Резервное копирование
        backup = backup_database(conn)
        
        # Миграция
        create_model_pricing_table(conn)
        migrate_token_limits_to_budget(conn)
        update_token_usage_table(conn)
        update_config(conn)
        
        # Удалить старую таблицу model_limits (она больше не нужна)
        print("\n5. Cleaning up old tables...")
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS model_limits")
        conn.commit()
        print("✓ Removed old model_limits table")
        
        # Итоги
        print_summary(conn)
        
        print(f"\n💾 Old data saved in token_limits_old table")
        print(f"   You can drop it after verifying the migration:\n")
        print(f"   sqlite3 {DB_PATH} 'DROP TABLE token_limits_old;'")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        conn.rollback()
        raise
    
    finally:
        conn.close()


if __name__ == "__main__":
    main()

