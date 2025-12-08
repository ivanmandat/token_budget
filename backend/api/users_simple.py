from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict
import logging
import sqlite3
import os

from models import UserStats, UpdateLimitRequest
from auth import get_current_user, is_admin

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["users"])

DB_PATH = os.getenv("OPENWEBUI_DB_PATH", "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db")


def get_db_connection_row_factory():
    """Подключение к БД с row_factory"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_users_from_db():
    """Получить пользователей напрямую из БД OpenWebUI"""
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, email, name FROM user")
        users = [dict(row) for row in cursor.fetchall()]
        return users
    except Exception as e:
        log.error(f"Error getting users from DB: {e}")
        return []
    finally:
        conn.close()


@router.get("", response_model=List[UserStats])
async def get_users(current_user: Dict = Depends(get_current_user)):
    """
    Получить список пользователей с лимитами.
    - Админ видит всех пользователей
    - Обычный пользователь видит только себя
    """
    # Получаем пользователей напрямую из БД
    users = get_users_from_db()
    users_dict = {u["id"]: u for u in users}
    
    # Получаем лимиты
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        # Если не админ, фильтруем только своего пользователя
        if is_admin(current_user):
            cursor.execute("""
                SELECT user_id, monthly_budget, current_month_spent, reset_date
                FROM token_limits
            """)
        else:
            cursor.execute("""
                SELECT user_id, monthly_budget, current_month_spent, reset_date
                FROM token_limits
                WHERE user_id = ?
            """, (current_user["id"],))
        
        limits = cursor.fetchall()
        
        result = []
        for limit in limits:
            user_id = limit["user_id"]
            user_info = users_dict.get(user_id, {})
            
            monthly_budget = limit["monthly_budget"]
            current_spent = limit["current_month_spent"]
            usage_percentage = (current_spent / monthly_budget * 100) if monthly_budget > 0 else 0
            
            result.append(UserStats(
                user_id=user_id,
                email=user_info.get("email"),
                name=user_info.get("name"),
                monthly_budget=monthly_budget,
                current_month_spent=current_spent,
                reset_date=limit["reset_date"],
                usage_percentage=round(usage_percentage, 2)
            ))
        
        return result
    except Exception as e:
        log.error(f"Error getting user limits: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.get("/{user_id}/limit", response_model=UserStats)
async def get_user_limit_endpoint(user_id: str, current_user: Dict = Depends(get_current_user)):
    """
    Получить бюджет конкретного пользователя.
    - Админ может смотреть любого
    - Пользователь может смотреть только себя
    """
    # Проверка прав доступа
    if not is_admin(current_user) and current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    users = get_users_from_db()
    user_info = next((u for u in users if u.get("id") == user_id), {})
    
    conn = get_db_connection_row_factory()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT user_id, monthly_budget, current_month_spent, reset_date
            FROM token_limits 
            WHERE user_id = ?
        """, (user_id,))
        
        limit = cursor.fetchone()
        
        if not limit:
            raise HTTPException(status_code=404, detail="User budget not found")
        
        monthly_budget = limit["monthly_budget"]
        current_spent = limit["current_month_spent"]
        usage_percentage = (current_spent / monthly_budget * 100) if monthly_budget > 0 else 0
        
        return UserStats(
            user_id=user_id,
            email=user_info.get("email"),
            name=user_info.get("name"),
            monthly_budget=monthly_budget,
            current_month_spent=current_spent,
            reset_date=limit["reset_date"],
            usage_percentage=round(usage_percentage, 2)
        )
    finally:
        conn.close()


@router.put("/{user_id}/limit")
async def update_user_limit_endpoint(user_id: str, request: UpdateLimitRequest, current_user: Dict = Depends(get_current_user)):
    """
    Обновить бюджет пользователя.
    - Только админ может изменять бюджеты
    """
    if not is_admin(current_user):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    if request.monthly_budget < 0:
        raise HTTPException(status_code=400, detail="Monthly budget must be non-negative")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE token_limits 
            SET monthly_budget = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (request.monthly_budget, user_id))
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        conn.commit()
        
        return {
            "status": "success",
            "user_id": user_id,
            "new_budget": request.monthly_budget
        }
    except sqlite3.Error as e:
        conn.rollback()
        log.error(f"Database error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.get("/{user_id}/stats")
async def get_user_stats_endpoint(user_id: str, days: int = 30, current_user: Dict = Depends(get_current_user)):
    """
    Получить статистику пользователя.
    - Админ может смотреть статистику любого
    - Пользователь может смотреть только свою
    """
    # Проверка прав доступа
    if not is_admin(current_user) and current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if days < 1 or days > 365:
        raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
    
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
                AND timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY DATE(timestamp), model_name
            ORDER BY date DESC
        """, (user_id, days))
        
        daily_stats = [dict(row) for row in cursor.fetchall()]
        
        # Статистика по моделям (с правильным подсчётом запросов!)
        cursor.execute("""
            SELECT 
                model_name,
                COUNT(*) as request_count,
                SUM(input_tokens + output_tokens) as total_tokens,
                SUM(cost_usd) as total_cost
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY model_name
            ORDER BY total_cost DESC
        """, (user_id, days))
        
        model_stats = [dict(row) for row in cursor.fetchall()]
        
        # Сводка за текущий месяц
        cursor.execute("""
            SELECT 
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens,
                COUNT(*) as request_count,
                COUNT(DISTINCT model_name) as models_count
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= date('now', 'start of month')
        """, (user_id,))
        
        current_month = dict(cursor.fetchone() or {})
        
        # Сводка за последние 30 дней
        cursor.execute("""
            SELECT 
                SUM(cost_usd) as total_cost,
                SUM(input_tokens + output_tokens) as total_tokens,
                COUNT(*) as request_count
            FROM token_usage
            WHERE user_id = ?
                AND timestamp >= datetime('now', '-30 days')
        """, (user_id,))
        
        last_30_days = dict(cursor.fetchone() or {})
        
        return {
            "user_id": user_id,
            "period_days": days,
            "daily_stats": daily_stats,
            "model_stats": model_stats,
            "summary": {
                "current_month": current_month,
                "last_30_days": last_30_days
            }
        }
    finally:
        conn.close()

