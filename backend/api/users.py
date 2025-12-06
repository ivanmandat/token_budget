from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging

from models import UserStats, UpdateLimitRequest
from database import (
    get_all_user_limits,
    get_user_limit,
    update_user_limit,
    get_user_stats,
    get_user_usage_summary
)
from sync import sync_users_from_openwebui
import httpx
import os

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["users"])

OPENWEBUI_URL = os.getenv("OPENWEBUI_URL", "https://llm.krit.pro")
OPENWEBUI_API_KEY = os.getenv("OPENWEBUI_API_KEY")


async def get_openwebui_users() -> List[dict]:
    """Получить список пользователей из OpenWebUI"""
    if not OPENWEBUI_API_KEY:
        return []
    
    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            response = await client.get(
                f"{OPENWEBUI_URL}/api/v1/users",
                headers={"Authorization": f"Bearer {OPENWEBUI_API_KEY}"}
            )
            
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        log.warning(f"Failed to fetch users from OpenWebUI: {e}")
    
    return []


@router.get("", response_model=List[UserStats])
async def get_users():
    """Получить список пользователей с лимитами"""
    # Синхронизируем пользователей
    try:
        await sync_users_from_openwebui()
    except Exception as e:
        log.warning(f"Failed to sync users: {e}")
    
    # Получаем пользователей из OpenWebUI
    users = await get_openwebui_users()
    users_dict = {u.get("id"): u for u in users if u.get("id")}
    
    # Получаем лимиты из БД
    limits = get_all_user_limits()
    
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


@router.get("/{user_id}/limit", response_model=UserStats)
async def get_user_limit_endpoint(user_id: str):
    """Получить бюджет конкретного пользователя"""
    limit = get_user_limit(user_id)
    
    if not limit:
        raise HTTPException(status_code=404, detail="User budget not found")
    
    # Получаем информацию о пользователе из OpenWebUI
    users = await get_openwebui_users()
    user_info = next((u for u in users if u.get("id") == user_id), {})
    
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


@router.put("/{user_id}/limit")
async def update_user_limit_endpoint(user_id: str, request: UpdateLimitRequest):
    """Обновить бюджет пользователя"""
    if request.monthly_budget < 0:
        raise HTTPException(status_code=400, detail="Monthly budget must be non-negative")
    
    update_user_limit(user_id, request.monthly_budget)
    
    return {
        "status": "success",
        "user_id": user_id,
        "new_budget": request.monthly_budget
    }


@router.get("/{user_id}/stats")
async def get_user_stats_endpoint(user_id: str, days: int = 30):
    """Получить статистику пользователя"""
    if days < 1 or days > 365:
        raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
    
    stats = get_user_stats(user_id, days)
    summary = get_user_usage_summary(user_id)
    
    return {
        "user_id": user_id,
        "period_days": days,
        "daily_stats": stats,
        "summary": summary
    }

