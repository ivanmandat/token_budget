from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TokenLimit(BaseModel):
    user_id: str
    monthly_limit: int
    current_month_tokens: int
    reset_date: str


class UserStats(BaseModel):
    user_id: str
    email: Optional[str] = None
    name: Optional[str] = None
    monthly_limit: int
    current_month_tokens: int
    reset_date: str
    usage_percentage: float


class UpdateLimitRequest(BaseModel):
    monthly_limit: int


class ConfigItem(BaseModel):
    key: str
    value: str


class ConfigResponse(BaseModel):
    default_monthly_limit: int


class UpdateConfigRequest(BaseModel):
    default_monthly_limit: int


class UsageStat(BaseModel):
    date: str
    total_tokens: int
    model_name: Optional[str] = None


class SyncResponse(BaseModel):
    status: str
    users_total: int
    new_users: int


# Model Limits models
class ModelLimit(BaseModel):
    """Правило лимита для модели"""
    id: int
    model_pattern: str
    monthly_limit: Optional[int]  # None = безлимит
    description: Optional[str] = None
    priority: int = 100
    is_active: bool = True
    created_at: str
    updated_at: str


class CreateModelLimit(BaseModel):
    """Создание нового правила лимита"""
    model_pattern: str
    monthly_limit: Optional[int] = None  # None = безлимит
    description: Optional[str] = None
    priority: int = 100


class UpdateModelLimit(BaseModel):
    """Обновление правила лимита"""
    monthly_limit: Optional[int] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None

