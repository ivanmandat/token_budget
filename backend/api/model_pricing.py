"""
API endpoints для управления ценами моделей (model pricing)
"""

from fastapi import APIRouter, HTTPException
from typing import List
import logging
import sqlite3
import os

from models import ModelPricing, CreateModelPricing, UpdateModelPricing

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/model-pricing", tags=["model-pricing"])

DB_PATH = os.getenv(
    "OPENWEBUI_DB_PATH",
    "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db"
)


def get_db_connection():
    """Подключение к БД с row_factory"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@router.get("", response_model=List[ModelPricing])
@router.get("/", response_model=List[ModelPricing])
async def get_model_pricing():
    """
    Получить все правила ценообразования моделей
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, model_pattern, input_price_per_1m, output_price_per_1m, 
                   description, priority, is_active, created_at, updated_at
            FROM model_pricing
            ORDER BY priority ASC, model_pattern ASC
        """)
        
        rows = cursor.fetchall()
        
        return [
            ModelPricing(
                id=row["id"],
                model_pattern=row["model_pattern"],
                input_price_per_1m=row["input_price_per_1m"],
                output_price_per_1m=row["output_price_per_1m"],
                description=row["description"],
                priority=row["priority"],
                is_active=bool(row["is_active"]),
                created_at=row["created_at"],
                updated_at=row["updated_at"]
            )
            for row in rows
        ]
        
    except Exception as e:
        log.error(f"Error getting model pricing: {e}")
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        conn.close()


@router.post("", response_model=ModelPricing)
@router.post("/", response_model=ModelPricing)
async def create_model_pricing(request: CreateModelPricing):
    """
    Создать новое правило ценообразования для модели
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO model_pricing 
            (model_pattern, input_price_per_1m, output_price_per_1m, description, priority)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.model_pattern,
            request.input_price_per_1m,
            request.output_price_per_1m,
            request.description,
            request.priority
        ))
        
        conn.commit()
        pricing_id = cursor.lastrowid
        
        # Получить созданную запись
        cursor.execute("""
            SELECT id, model_pattern, input_price_per_1m, output_price_per_1m,
                   description, priority, is_active, created_at, updated_at
            FROM model_pricing
            WHERE id = ?
        """, (pricing_id,))
        
        row = cursor.fetchone()
        
        log.info(f"Created pricing rule: {request.model_pattern} ${request.input_price_per_1m}/${request.output_price_per_1m}")
        
        return ModelPricing(
            id=row["id"],
            model_pattern=row["model_pattern"],
            input_price_per_1m=row["input_price_per_1m"],
            output_price_per_1m=row["output_price_per_1m"],
            description=row["description"],
            priority=row["priority"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )
        
    except sqlite3.IntegrityError as e:
        log.error(f"Integrity error creating pricing: {e}")
        raise HTTPException(status_code=400, detail="Model pattern already exists")
    except Exception as e:
        log.error(f"Error creating pricing: {e}")
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        conn.close()


@router.put("/{pricing_id}", response_model=ModelPricing)
@router.put("/{pricing_id}/", response_model=ModelPricing)
async def update_model_pricing(pricing_id: int, request: UpdateModelPricing):
    """
    Обновить правило ценообразования
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Проверить существование
        cursor.execute("SELECT id FROM model_pricing WHERE id = ?", (pricing_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Pricing rule not found")
        
        # Собрать список полей для обновления
        updates = []
        params = []
        
        if request.input_price_per_1m is not None:
            updates.append("input_price_per_1m = ?")
            params.append(request.input_price_per_1m)
        
        if request.output_price_per_1m is not None:
            updates.append("output_price_per_1m = ?")
            params.append(request.output_price_per_1m)
        
        if request.description is not None:
            updates.append("description = ?")
            params.append(request.description)
        
        if request.priority is not None:
            updates.append("priority = ?")
            params.append(request.priority)
        
        if request.is_active is not None:
            updates.append("is_active = ?")
            params.append(1 if request.is_active else 0)
        
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(pricing_id)
            
            query = f"UPDATE model_pricing SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
        
        # Получить обновлённую запись
        cursor.execute("""
            SELECT id, model_pattern, input_price_per_1m, output_price_per_1m,
                   description, priority, is_active, created_at, updated_at
            FROM model_pricing
            WHERE id = ?
        """, (pricing_id,))
        
        row = cursor.fetchone()
        
        log.info(f"Updated pricing rule {pricing_id}")
        
        return ModelPricing(
            id=row["id"],
            model_pattern=row["model_pattern"],
            input_price_per_1m=row["input_price_per_1m"],
            output_price_per_1m=row["output_price_per_1m"],
            description=row["description"],
            priority=row["priority"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error updating pricing: {e}")
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        conn.close()


@router.delete("/{pricing_id}")
@router.delete("/{pricing_id}/")
async def delete_model_pricing(pricing_id: int):
    """
    Удалить правило ценообразования
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id FROM model_pricing WHERE id = ?", (pricing_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Pricing rule not found")
        
        cursor.execute("DELETE FROM model_pricing WHERE id = ?", (pricing_id,))
        conn.commit()
        
        log.info(f"Deleted pricing rule {pricing_id}")
        
        return {"status": "success", "id": pricing_id}
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error deleting pricing: {e}")
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        conn.close()
