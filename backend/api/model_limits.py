"""
API endpoints для управления лимитами моделей
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
import logging
import sqlite3
import os

from models import ModelLimit, CreateModelLimit, UpdateModelLimit

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/model-limits", tags=["model-limits"])

DB_PATH = os.getenv(
    "OPENWEBUI_DB_PATH",
    "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"
)


def get_db_connection():
    """Подключение к БД с row_factory"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("/", response_model=List[ModelLimit])
async def get_model_limits():
    """
    Получить все правила лимитов моделей
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, model_pattern, monthly_limit, description, 
                   priority, is_active, created_at, updated_at
            FROM model_limits
            ORDER BY priority ASC
        """)
        
        limits = []
        for row in cursor.fetchall():
            limits.append({
                "id": row["id"],
                "model_pattern": row["model_pattern"],
                "monthly_limit": row["monthly_limit"],
                "description": row["description"],
                "priority": row["priority"],
                "is_active": bool(row["is_active"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"]
            })
        
        return limits
        
    except Exception as e:
        log.error(f"Error fetching model limits: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.get("/{limit_id}", response_model=ModelLimit)
async def get_model_limit(limit_id: int):
    """
    Получить конкретное правило по ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, model_pattern, monthly_limit, description,
                   priority, is_active, created_at, updated_at
            FROM model_limits
            WHERE id = ?
        """, (limit_id,))
        
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Model limit not found")
        
        return {
            "id": row["id"],
            "model_pattern": row["model_pattern"],
            "monthly_limit": row["monthly_limit"],
            "description": row["description"],
            "priority": row["priority"],
            "is_active": bool(row["is_active"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"]
        }
        
    finally:
        conn.close()


@router.post("/", response_model=ModelLimit)
async def create_model_limit(request: CreateModelLimit):
    """
    Создать новое правило лимита для модели
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем что паттерн не существует
        cursor.execute(
            "SELECT id FROM model_limits WHERE model_pattern = ?",
            (request.model_pattern,)
        )
        
        if cursor.fetchone():
            raise HTTPException(
                status_code=400,
                detail=f"Pattern '{request.model_pattern}' already exists"
            )
        
        # Создаём новое правило
        cursor.execute("""
            INSERT INTO model_limits 
            (model_pattern, monthly_limit, description, priority, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.model_pattern,
            request.monthly_limit,
            request.description,
            request.priority,
            1  # по умолчанию активно
        ))
        
        new_id = cursor.lastrowid
        conn.commit()
        
        # Возвращаем созданное правило
        cursor.execute("""
            SELECT id, model_pattern, monthly_limit, description,
                   priority, is_active, created_at, updated_at
            FROM model_limits
            WHERE id = ?
        """, (new_id,))
        
        row = cursor.fetchone()
        
        log.info(f"Created model limit: {request.model_pattern} -> {request.monthly_limit}")
        
        return {
            "id": row["id"],
            "model_pattern": row["model_pattern"],
            "monthly_limit": row["monthly_limit"],
            "description": row["description"],
            "priority": row["priority"],
            "is_active": bool(row["is_active"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        log.error(f"Error creating model limit: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.put("/{limit_id}", response_model=ModelLimit)
async def update_model_limit(limit_id: int, request: UpdateModelLimit):
    """
    Обновить существующее правило
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверяем что правило существует
        cursor.execute("SELECT id FROM model_limits WHERE id = ?", (limit_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Model limit not found")
        
        # Строим запрос обновления динамически
        updates = []
        params = []
        
        if request.monthly_limit is not None:
            updates.append("monthly_limit = ?")
            params.append(request.monthly_limit)
        
        if request.description is not None:
            updates.append("description = ?")
            params.append(request.description)
        
        if request.priority is not None:
            updates.append("priority = ?")
            params.append(request.priority)
        
        if request.is_active is not None:
            updates.append("is_active = ?")
            params.append(1 if request.is_active else 0)
        
        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(limit_id)
        
        query = f"UPDATE model_limits SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()
        
        # Возвращаем обновлённое правило
        cursor.execute("""
            SELECT id, model_pattern, monthly_limit, description,
                   priority, is_active, created_at, updated_at
            FROM model_limits
            WHERE id = ?
        """, (limit_id,))
        
        row = cursor.fetchone()
        
        log.info(f"Updated model limit {limit_id}")
        
        return {
            "id": row["id"],
            "model_pattern": row["model_pattern"],
            "monthly_limit": row["monthly_limit"],
            "description": row["description"],
            "priority": row["priority"],
            "is_active": bool(row["is_active"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        log.error(f"Error updating model limit: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.delete("/{limit_id}")
async def delete_model_limit(limit_id: int):
    """
    Удалить правило лимита
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT model_pattern FROM model_limits WHERE id = ?", (limit_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Model limit not found")
        
        pattern = row["model_pattern"]
        
        cursor.execute("DELETE FROM model_limits WHERE id = ?", (limit_id,))
        conn.commit()
        
        log.info(f"Deleted model limit {limit_id} ({pattern})")
        
        return {"status": "success", "message": f"Deleted rule for '{pattern}'"}
        
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        log.error(f"Error deleting model limit: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


@router.get("/stats/by-model")
async def get_stats_by_model(days: int = 30):
    """
    Получить статистику использования токенов по моделям
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                model_name,
                COUNT(*) as requests,
                SUM(tokens_used) as total_tokens,
                AVG(tokens_used) as avg_tokens,
                MIN(tokens_used) as min_tokens,
                MAX(tokens_used) as max_tokens,
                COUNT(DISTINCT user_id) as unique_users
            FROM token_usage
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY model_name
            ORDER BY total_tokens DESC
        """, (days,))
        
        stats = []
        for row in cursor.fetchall():
            stats.append({
                "model_name": row["model_name"],
                "requests": row["requests"],
                "total_tokens": row["total_tokens"],
                "avg_tokens": round(row["avg_tokens"], 2) if row["avg_tokens"] else 0,
                "min_tokens": row["min_tokens"],
                "max_tokens": row["max_tokens"],
                "unique_users": row["unique_users"]
            })
        
        return {
            "period_days": days,
            "models": stats
        }
        
    except Exception as e:
        log.error(f"Error fetching model stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

