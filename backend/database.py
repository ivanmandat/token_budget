import sqlite3
import os
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

log = logging.getLogger(__name__)

# Путь к БД OpenWebUI
DB_PATH = os.getenv("OPENWEBUI_DB_PATH", "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db")


def get_db_connection():
    """Подключение к БД OpenWebUI"""
    return sqlite3.connect(DB_PATH)


def get_db_connection_row_factory():
    """Подключение к БД с row_factory для удобной работы"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_tables():
    """Создание таблиц для лимитов и статистики"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Таблица лимитов пользователей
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
        
        # Таблица статистики использования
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
        
        # Таблица конфигурации
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_budget_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Инициализация дефолтного лимита, если его нет
        cursor.execute("""
            INSERT OR IGNORE INTO token_budget_config (key, value)
            VALUES ('default_monthly_limit', '1000000')
        """)
        
        conn.commit()
        log.info("Token budget tables initialized successfully")
    except Exception as e:
        log.error(f"Error initializing tables: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_default_limit() -> int:
    """Получить дефолтный лимит из конфигурации"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT value FROM token_budget_config 
            WHERE key = 'default_monthly_limit'
        """)
        result = cursor.fetchone()
        if result:
            return int(result[0])
    except Exception as e:
        log.error(f"Error getting default limit: {e}")
    finally:
        conn.close()
    
    return 1000000  # Дефолтное значение


def set_default_limit(limit: int):
    """Установить дефолтный лимит"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO token_budget_config (key, value, updated_at)
            VALUES ('default_monthly_limit', ?, CURRENT_TIMESTAMP)
        """, (str(limit),))
        conn.commit()
        log.info(f"Default limit updated to {limit}")
    except Exception as e:
        log.error(f"Error setting default limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_user_limit(user_id: str) -> Optional[Dict[str, Any]]:
    """Получить лимит пользователя"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, monthly_limit, current_month_tokens, reset_date
            FROM token_limits 
            WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        if row:
            return dict(row)
    except Exception as e:
        log.error(f"Error getting user limit: {e}")
    finally:
        conn.close()
    
    return None


def create_user_limit(user_id: str, limit: int, reset_date: str = None):
    """Создать запись лимита для пользователя"""
    if reset_date is None:
        reset_date = (datetime.now() + timedelta(days=32)).replace(day=1).date().isoformat()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO token_limits (user_id, monthly_limit, reset_date)
            VALUES (?, ?, ?)
        """, (user_id, limit, reset_date))
        conn.commit()
        log.info(f"Created token limit for user {user_id}: {limit} tokens/month")
    except sqlite3.IntegrityError:
        # Запись уже существует
        pass
    except Exception as e:
        log.error(f"Error creating user limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def update_user_limit(user_id: str, monthly_limit: int):
    """Обновить лимит пользователя"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE token_limits 
            SET monthly_limit = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (monthly_limit, user_id))
        
        if cursor.rowcount == 0:
            # Создаём запись если её нет
            default_limit = get_default_limit()
            create_user_limit(user_id, monthly_limit)
        else:
            conn.commit()
            log.info(f"Updated limit for user {user_id}: {monthly_limit} tokens/month")
    except Exception as e:
        log.error(f"Error updating user limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_all_user_limits() -> List[Dict[str, Any]]:
    """Получить все лимиты пользователей"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, monthly_limit, current_month_tokens, reset_date
            FROM token_limits
            ORDER BY user_id
        """)
        return [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        log.error(f"Error getting all user limits: {e}")
        return []
    finally:
        conn.close()


def get_user_stats(user_id: str, days: int = 30) -> List[Dict[str, Any]]:
    """Получить статистику пользователя"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                SUM(tokens_used) as total_tokens,
                model_name
            FROM token_usage
            WHERE user_id = ? 
                AND timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY DATE(timestamp), model_name
            ORDER BY date DESC
        """, (user_id, days))
        
        return [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        log.error(f"Error getting user stats: {e}")
        return []
    finally:
        conn.close()


def get_user_usage_summary(user_id: str) -> Dict[str, Any]:
    """Получить сводку использования токенов пользователем"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        # Текущий месяц
        cursor.execute("""
            SELECT 
                SUM(tokens_used) as total_tokens,
                COUNT(*) as request_count,
                COUNT(DISTINCT model_name) as models_count
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= date('now', 'start of month')
        """, (user_id,))
        
        current_month = cursor.fetchone()
        
        # За последние 30 дней
        cursor.execute("""
            SELECT 
                SUM(tokens_used) as total_tokens,
                COUNT(*) as request_count
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= datetime('now', '-30 days')
        """, (user_id,))
        
        last_30_days = cursor.fetchone()
        
        return {
            "current_month": dict(current_month) if current_month else {},
            "last_30_days": dict(last_30_days) if last_30_days else {}
        }
    except Exception as e:
        log.error(f"Error getting user usage summary: {e}")
        return {}
    finally:
        conn.close()


# Инициализация таблиц при импорте
init_tables()

