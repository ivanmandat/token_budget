import sqlite3
import os
import logging
from datetime import datetime, timedelta, date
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


def get_default_budget() -> float:
    """Получить дефолтный бюджет из конфигурации"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT value FROM token_budget_config 
            WHERE key = 'default_monthly_budget'
        """)
        result = cursor.fetchone()
        if result:
            return float(result[0])
    except Exception as e:
        log.error(f"Error getting default budget: {e}")
    finally:
        conn.close()
    
    return 20.0  # Дефолтный бюджет $20/month


def set_default_budget(budget: float):
    """Установить дефолтный бюджет"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO token_budget_config (key, value, updated_at)
            VALUES ('default_monthly_budget', ?, CURRENT_TIMESTAMP)
        """, (str(budget),))
        conn.commit()
        log.info(f"Default budget set to ${budget}")
    except Exception as e:
        log.error(f"Error setting default budget: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_all_user_limits() -> List[Dict[str, Any]]:
    """Получить все лимиты пользователей"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, monthly_budget, current_month_spent, reset_date, created_at, updated_at
            FROM token_limits
            ORDER BY current_month_spent DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    except Exception as e:
        log.error(f"Error getting all limits: {e}")
        return []
    finally:
        conn.close()


def get_user_limit(user_id: str) -> Optional[Dict[str, Any]]:
    """Получить лимит конкретного пользователя"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, monthly_budget, current_month_spent, reset_date, created_at, updated_at
            FROM token_limits
            WHERE user_id = ?
        """, (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    except Exception as e:
        log.error(f"Error getting user limit: {e}")
        return None
    finally:
        conn.close()


def update_user_limit(user_id: str, monthly_budget: float):
    """Обновить месячный бюджет пользователя"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE token_limits
            SET monthly_budget = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (monthly_budget, user_id))
        
        if cursor.rowcount == 0:
            # Создать новую запись если пользователя нет
            reset_date = (date.today() + timedelta(days=32)).replace(day=1)
            cursor.execute("""
                INSERT INTO token_limits (user_id, monthly_budget, current_month_spent, reset_date)
                VALUES (?, ?, 0.0, ?)
            """, (user_id, monthly_budget, reset_date.isoformat()))
        
        conn.commit()
        log.info(f"Updated budget for {user_id}: ${monthly_budget}")
    except Exception as e:
        log.error(f"Error updating user limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_user_stats(user_id: str, days: int = 30) -> Dict[str, Any]:
    """Получить статистику использования пользователя"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        # Дневная статистика
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens,
                model_name
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= datetime('now', ? || ' days')
            GROUP BY DATE(timestamp), model_name
            ORDER BY date DESC
        """, (user_id, -days))
        
        daily_stats = [dict(row) for row in cursor.fetchall()]
        
        # Итоги текущего месяца
        cursor.execute("""
            SELECT 
                COUNT(*) as request_count,
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens,
                COUNT(DISTINCT model_name) as models_count
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= date('now', 'start of month')
        """, (user_id,))
        
        current_month = dict(cursor.fetchone())
        
        # Итоги за последние 30 дней
        cursor.execute("""
            SELECT 
                COUNT(*) as request_count,
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= datetime('now', '-30 days')
        """, (user_id,))
        
        last_30_days = dict(cursor.fetchone())
        
        return {
            "user_id": user_id,
            "period_days": days,
            "daily_stats": daily_stats,
            "summary": {
                "current_month": current_month,
                "last_30_days": last_30_days
            }
        }
    except Exception as e:
        log.error(f"Error getting user stats: {e}")
        return {"user_id": user_id, "period_days": days, "daily_stats": [], "summary": {}}
    finally:
        conn.close()


def get_user_usage_summary(user_id: str) -> Dict[str, Any]:
    """Получить краткую сводку использования"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens,
                COUNT(*) as request_count,
                MAX(timestamp) as last_request
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= date('now', 'start of month')
        """, (user_id,))
        
        return dict(cursor.fetchone())
    except Exception as e:
        log.error(f"Error getting usage summary: {e}")
        return {}
    finally:
        conn.close()


def ensure_user_exists(user_id: str):
    """Убедиться что запись пользователя существует"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT user_id FROM token_limits WHERE user_id = ?", (user_id,))
        if not cursor.fetchone():
            default_budget = get_default_budget()
            reset_date = (date.today() + timedelta(days=32)).replace(day=1)
            
            cursor.execute("""
                INSERT INTO token_limits (user_id, monthly_budget, current_month_spent, reset_date)
                VALUES (?, ?, 0.0, ?)
            """, (user_id, default_budget, reset_date.isoformat()))
            conn.commit()
            log.info(f"Created budget entry for {user_id}: ${default_budget}/month")
    except Exception as e:
        log.error(f"Error ensuring user exists: {e}")
        conn.rollback()
    finally:
        conn.close()
