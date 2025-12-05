from fastapi import APIRouter, HTTPException
import logging

from models import ConfigResponse, UpdateConfigRequest
from database import get_default_limit, set_default_limit

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("", response_model=ConfigResponse)
async def get_config():
    """Получить конфигурацию"""
    default_limit = get_default_limit()
    
    return ConfigResponse(
        default_monthly_limit=default_limit
    )


@router.put("")
async def update_config(request: UpdateConfigRequest):
    """Обновить конфигурацию"""
    if request.default_monthly_limit < 0:
        raise HTTPException(
            status_code=400,
            detail="Default monthly limit must be non-negative"
        )
    
    set_default_limit(request.default_monthly_limit)
    
    return {
        "status": "success",
        "default_monthly_limit": request.default_monthly_limit
    }

