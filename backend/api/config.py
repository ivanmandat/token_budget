from fastapi import APIRouter, HTTPException
import logging

from models import ConfigResponse, UpdateConfigRequest
from database import get_default_budget, set_default_budget

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("", response_model=ConfigResponse)
async def get_config():
    """Получить конфигурацию"""
    default_budget = get_default_budget()
    
    return ConfigResponse(
        default_monthly_budget=default_budget
    )


@router.put("")
async def update_config(request: UpdateConfigRequest):
    """Обновить конфигурацию"""
    if request.default_monthly_budget < 0:
        raise HTTPException(
            status_code=400,
            detail="Default monthly budget must be non-negative"
        )
    
    set_default_budget(request.default_monthly_budget)
    
    return {
        "status": "success",
        "default_monthly_budget": request.default_monthly_budget
    }

