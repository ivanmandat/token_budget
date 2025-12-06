#!/usr/bin/env python3
"""
Скрипт обновления цен моделей на актуальные (декабрь 2025)
"""

import sqlite3
import sys
from datetime import datetime

# Путь к базе данных OpenWebUI
DB_PATH = "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"

# Актуальные цены на декабрь 2025 (цены в USD за 1M токенов)
PRICING_2025 = [
    # OpenAI GPT-5 series
    {
        "model_pattern": "gpt-5.1*",
        "input_price": 3.00,
        "output_price": 12.00,
        "priority": 100,
        "description": "GPT-5.1 - Latest flagship model from OpenAI (Dec 2025)",
        "is_active": True
    },
    {
        "model_pattern": "gpt-5",
        "input_price": 1.25,
        "output_price": 10.00,
        "priority": 90,
        "description": "GPT-5 - Flagship model from OpenAI",
        "is_active": True
    },
    {
        "model_pattern": "gpt-5-mini*",
        "input_price": 0.25,
        "output_price": 2.00,
        "priority": 95,
        "description": "GPT-5-mini - Optimized for simple tasks",
        "is_active": True
    },
    {
        "model_pattern": "gpt-5-nano*",
        "input_price": 0.05,
        "output_price": 0.40,
        "priority": 98,
        "description": "GPT-5-nano - Ultra-efficient for batch processing",
        "is_active": True
    },
    
    # OpenAI GPT-4 series
    {
        "model_pattern": "gpt-4o",
        "input_price": 2.50,
        "output_price": 10.00,
        "priority": 80,
        "description": "GPT-4o - Previous generation flagship",
        "is_active": True
    },
    {
        "model_pattern": "gpt-4o-mini*",
        "input_price": 0.15,
        "output_price": 0.60,
        "priority": 85,
        "description": "GPT-4o-mini - Cost-effective GPT-4 variant",
        "is_active": True
    },
    {
        "model_pattern": "gpt-4-turbo*",
        "input_price": 2.50,
        "output_price": 10.00,
        "priority": 70,
        "description": "GPT-4-turbo - Legacy model",
        "is_active": True
    },
    
    # Anthropic Claude 4 series
    {
        "model_pattern": "claude-opus-4.1*",
        "input_price": 15.00,
        "output_price": 75.00,
        "priority": 100,
        "description": "Claude Opus 4.1 - Maximum quality reasoning model",
        "is_active": True
    },
    {
        "model_pattern": "claude-sonnet-4*",
        "input_price": 3.00,
        "output_price": 15.00,
        "priority": 90,
        "description": "Claude Sonnet 4 - Balanced performance (1M context)",
        "is_active": True
    },
    {
        "model_pattern": "claude-3.5-sonnet*",
        "input_price": 3.00,
        "output_price": 15.00,
        "priority": 80,
        "description": "Claude 3.5 Sonnet - Previous generation",
        "is_active": True
    },
    {
        "model_pattern": "claude-3-haiku*",
        "input_price": 0.25,
        "output_price": 1.25,
        "priority": 85,
        "description": "Claude 3 Haiku - Fast and cost-effective",
        "is_active": True
    },
    
    # DeepSeek
    {
        "model_pattern": "deepseek-r1*",
        "input_price": 0.55,
        "output_price": 2.19,
        "priority": 90,
        "description": "DeepSeek-R1 - Best price for reasoning tasks",
        "is_active": True
    },
    {
        "model_pattern": "deepseek-chat*",
        "input_price": 0.27,
        "output_price": 1.10,
        "priority": 85,
        "description": "DeepSeek-Chat - Ultra-affordable Chinese model",
        "is_active": True
    },
    {
        "model_pattern": "deepseek*",
        "input_price": 0.27,
        "output_price": 1.10,
        "priority": 80,
        "description": "DeepSeek - General pattern",
        "is_active": True
    },
    
    # Google Gemini 3 series
    {
        "model_pattern": "gemini-3.0-pro*",
        "input_price": 5.00,
        "output_price": 25.00,
        "priority": 100,
        "description": "Gemini 3.0 Pro - Latest Google flagship (512K context)",
        "is_active": True
    },
    {
        "model_pattern": "gemini-2.5-pro*",
        "input_price": 3.00,
        "output_price": 15.00,
        "priority": 90,
        "description": "Gemini 2.5 Pro - High-quality reasoning (1M context)",
        "is_active": True
    },
    {
        "model_pattern": "gemini-2.5-flash",
        "input_price": 0.30,
        "output_price": 2.50,
        "priority": 85,
        "description": "Gemini 2.5 Flash - Fast and balanced",
        "is_active": True
    },
    {
        "model_pattern": "gemini-2.5-flash-lite*",
        "input_price": 0.10,
        "output_price": 0.40,
        "priority": 88,
        "description": "Gemini 2.5 Flash-Lite - Ultra-fast and cheap",
        "is_active": True
    },
    {
        "model_pattern": "gemini*",
        "input_price": 0.30,
        "output_price": 2.50,
        "priority": 70,
        "description": "Gemini - General pattern for older versions",
        "is_active": True
    },
    
    # Default fallback
    {
        "model_pattern": "*",
        "input_price": 1.00,
        "output_price": 3.00,
        "priority": 1,
        "description": "Default pricing for unknown models",
        "is_active": True
    }
]

def update_pricing():
    """Обновить цены моделей в базе данных"""
    print(f"Подключение к БД: {DB_PATH}")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Проверяем существование таблицы
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='model_pricing'
    """)
    
    if not cursor.fetchone():
        print("ОШИБКА: Таблица model_pricing не найдена!")
        print("Сначала запустите migrate_to_cost_based.py")
        conn.close()
        sys.exit(1)
    
    print("\n" + "="*80)
    print("ОБНОВЛЕНИЕ ЦЕН МОДЕЛЕЙ (ДЕКАБРЬ 2025)")
    print("="*80)
    
    # Создаём резервную копию
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"\n[1/3] Создание резервной копии текущих цен...")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS model_pricing_backup_""" + timestamp + """ AS 
        SELECT * FROM model_pricing
    """)
    
    backup_count = cursor.execute(f"SELECT COUNT(*) FROM model_pricing_backup_{timestamp}").fetchone()[0]
    print(f"      Сохранено {backup_count} записей в model_pricing_backup_{timestamp}")
    
    # Удаляем старые записи (кроме локальных моделей)
    print(f"\n[2/3] Удаление устаревших записей...")
    cursor.execute("""
        DELETE FROM model_pricing 
        WHERE model_pattern != 'ollama*'
        AND model_pattern != 'local*'
    """)
    
    deleted = cursor.rowcount
    print(f"      Удалено: {deleted} записей")
    
    # Добавляем новые цены
    print(f"\n[3/3] Добавление актуальных цен (декабрь 2025)...")
    
    for idx, pricing in enumerate(PRICING_2025, 1):
        cursor.execute("""
            INSERT INTO model_pricing 
            (model_pattern, input_price_per_1m, output_price_per_1m, priority, description, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            pricing["model_pattern"],
            pricing["input_price"],
            pricing["output_price"],
            pricing["priority"],
            pricing["description"],
            pricing["is_active"]
        ))
        
        print(f"      [{idx:2d}/{len(PRICING_2025)}] {pricing['model_pattern']:25s} | "
              f"${pricing['input_price']:6.2f} / ${pricing['output_price']:6.2f} per 1M | "
              f"Priority: {pricing['priority']:3d}")
    
    conn.commit()
    
    # Статистика
    print("\n" + "="*80)
    print("ИТОГИ ОБНОВЛЕНИЯ")
    print("="*80)
    
    cursor.execute("SELECT COUNT(*) FROM model_pricing WHERE is_active = 1")
    active_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM model_pricing WHERE is_active = 0")
    inactive_count = cursor.fetchone()[0]
    
    print(f"\nАктивных правил:       {active_count}")
    print(f"Неактивных правил:     {inactive_count}")
    print(f"Резервная копия:       model_pricing_backup_{timestamp}")
    
    # Показываем примеры обновлённых цен
    print("\n" + "-"*80)
    print("Топ-10 актуальных моделей (по приоритету):")
    print("-"*80)
    
    cursor.execute("""
        SELECT model_pattern, input_price_per_1m, output_price_per_1m, priority, description
        FROM model_pricing
        WHERE is_active = 1
        ORDER BY priority DESC
        LIMIT 10
    """)
    
    for row in cursor.fetchall():
        pattern, inp, outp, prio, desc = row
        print(f"{pattern:25s} | ${inp:6.2f} / ${outp:6.2f} | P:{prio:3d} | {desc[:40]}")
    
    conn.close()
    
    print("\n" + "="*80)
    print("ОБНОВЛЕНИЕ ЗАВЕРШЕНО УСПЕШНО!")
    print("="*80)
    print("\nТеперь перезапустите Backend API:")
    print("  ./service.sh restart")
    print("\nИ обновите Filter Function в OpenWebUI (Admin Panel → Functions)")
    print()

if __name__ == "__main__":
    try:
        update_pricing()
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

