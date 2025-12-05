#!/usr/bin/env python3
"""
Миграция: Добавление поддержки лимитов по моделям
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.getenv(
    "OPENWEBUI_DB_PATH",
    "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"
)


def migrate():
    """Применить миграцию для model_limits"""
    print("[>] Миграция: Добавление model_limits")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 1. Создаём таблицу model_limits
        print("[1] Создание таблицы model_limits...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS model_limits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_pattern TEXT NOT NULL UNIQUE,
                monthly_limit BIGINT,
                description TEXT,
                priority INTEGER DEFAULT 100,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Индекс для быстрого поиска
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_model_limits_pattern 
            ON model_limits(model_pattern, is_active)
        """)
        
        print("    [+] Таблица model_limits создана")
        
        # 2. Добавляем дефолтные правила (если их ещё нет)
        print("[2] Добавление дефолтных правил...")
        
        # Проверяем есть ли уже правила
        cursor.execute("SELECT COUNT(*) FROM model_limits")
        count = cursor.fetchone()[0]
        
        if count == 0:
            rules = [
                # Платные GPT модели - строгий лимит
                ('gpt-4*', 500000, 'GPT-4 модели (платные, строгий лимит)', 10),
                ('gpt-5*', 500000, 'GPT-5 модели (платные, строгий лимит)', 11),
                ('gpt-*', 1000000, 'Все остальные GPT модели', 19),
                
                # DeepSeek - более мягкий лимит (дешевле)
                ('deepseek-*', 2000000, 'DeepSeek модели (дешевле GPT)', 20),
                
                # Claude
                ('claude-*', 1000000, 'Claude модели', 30),
                
                # Локальные модели - безлимит
                ('ollama/*', None, 'Локальные Ollama модели (безлимит)', 40),
                ('*/llama*', None, 'Все Llama модели (безлимит)', 41),
                
                # Gemini
                ('gemini-*', 1500000, 'Google Gemini модели', 50),
                
                # Дефолт для всех остальных
                ('*', 1000000, 'Дефолтный лимит для всех остальных моделей', 999),
            ]
            
            for pattern, limit, desc, priority in rules:
                cursor.execute("""
                    INSERT INTO model_limits 
                    (model_pattern, monthly_limit, description, priority)
                    VALUES (?, ?, ?, ?)
                """, (pattern, limit, desc, priority))
                print(f"    [+] {pattern:20} -> {limit if limit else 'безлимит':>10} ({desc})")
            
            print(f"    [+] Добавлено {len(rules)} правил")
        else:
            print(f"    [i] Уже есть {count} правил, пропускаем")
        
        # 3. Опционально: таблица для персональных лимитов (пока закомментировано)
        # Можно добавить позже если понадобится
        """
        print("[3] Создание таблицы user_model_limits...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_model_limits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                model_pattern TEXT NOT NULL,
                monthly_limit BIGINT,
                current_month_tokens BIGINT DEFAULT 0,
                reset_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, model_pattern)
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_user_model_limits 
            ON user_model_limits(user_id, model_pattern)
        ''')
        print("    [+] Таблица user_model_limits создана")
        """
        
        conn.commit()
        print("\n[+] Миграция успешно применена!")
        print("[i] Теперь можно настраивать лимиты для разных моделей")
        
        return True
        
    except Exception as e:
        print(f"[!] Ошибка миграции: {e}")
        conn.rollback()
        return False
        
    finally:
        conn.close()


def show_rules():
    """Показать текущие правила"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT model_pattern, monthly_limit, description, priority, is_active
            FROM model_limits
            ORDER BY priority
        """)
        
        rules = cursor.fetchall()
        
        if not rules:
            print("[i] Нет правил в БД")
            return
        
        print("\n[*] Текущие правила лимитов:")
        print("-" * 80)
        print(f"{'Pattern':<25} {'Limit':>15} {'Active':<8} {'Description'}")
        print("-" * 80)
        
        for pattern, limit, desc, priority, is_active in rules:
            limit_str = "безлимит" if limit is None else f"{limit:,}"
            active_str = "[ON]" if is_active else "[OFF]"
            print(f"{pattern:<25} {limit_str:>15} {active_str:<8} {desc}")
        
        print("-" * 80)
        
    finally:
        conn.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "show":
        show_rules()
    else:
        if migrate():
            show_rules()

