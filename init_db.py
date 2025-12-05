#!/usr/bin/env python3
"""Инициализация БД для Token Budget System"""

import sqlite3
from datetime import datetime, timedelta

DB_PATH = "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"

def init_db():
    print("=== Инициализация БД Token Budget ===")
    print(f"БД: {DB_PATH}")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Создание таблицы лимитов
        print("\n1. Создание таблицы token_limits...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_limits (
                user_id TEXT PRIMARY KEY,
                monthly_limit BIGINT NOT NULL DEFAULT 1000000,
                current_month_tokens BIGINT DEFAULT 0,
                reset_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("   ✅ Таблица token_limits создана")
        
        # Создание таблицы статистики
        print("\n2. Создание таблицы token_usage...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tokens_used INTEGER NOT NULL,
                model_name TEXT,
                request_id TEXT
            )
        """)
        print("   ✅ Таблица token_usage создана")
        
        # Создание таблицы конфигурации
        print("\n3. Создание таблицы token_budget_config...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_budget_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("   ✅ Таблица token_budget_config создана")
        
        # Установка дефолтного лимита
        print("\n4. Установка дефолтного лимита...")
        cursor.execute("""
            INSERT OR IGNORE INTO token_budget_config (key, value)
            VALUES ('default_monthly_limit', '1000000')
        """)
        print("   ✅ Дефолтный лимит: 1,000,000 токенов/месяц")
        
        # Получение списка пользователей
        print("\n5. Получение пользователей из OpenWebUI...")
        cursor.execute("SELECT id, email FROM user")
        users = cursor.fetchall()
        print(f"   Найдено пользователей: {len(users)}")
        
        # Создание записей лимитов для пользователей
        print("\n6. Создание записей лимитов для пользователей...")
        reset_date = (datetime.now() + timedelta(days=32)).replace(day=1).date()
        
        created = 0
        for user_id, email in users:
            cursor.execute("""
                INSERT OR IGNORE INTO token_limits (user_id, monthly_limit, reset_date)
                VALUES (?, 1000000, ?)
            """, (user_id, reset_date))
            if cursor.rowcount > 0:
                created += 1
                print(f"   ✅ {email}: лимит 1,000,000 токенов")
        
        print(f"\n   Создано новых записей: {created}")
        print(f"   Всего пользователей с лимитами: {len(users)}")
        
        conn.commit()
        
        # Проверка результатов
        print("\n7. Проверка созданных лимитов...")
        cursor.execute("""
            SELECT user_id, monthly_limit, current_month_tokens, reset_date 
            FROM token_limits
            LIMIT 5
        """)
        limits = cursor.fetchall()
        
        print("\n   Примеры лимитов:")
        for user_id, limit, current, reset_date in limits:
            print(f"   - {user_id[:20]}...: {limit:,} токенов, использовано: {current:,}, сброс: {reset_date}")
        
        print("\n✅ Инициализация завершена успешно!")
        print(f"\nТеперь можно:")
        print("1. Открыть http://localhost:3000 для управления лимитами")
        print("2. Filter Function автоматически будет ограничивать запросы")
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()

