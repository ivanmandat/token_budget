from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TokenLimit(BaseModel):
    """DEPRECATED: Use UserBudget instead"""
    user_id: str
    monthly_budget: float  # USD
    current_month_spent: float  # USD
    reset_date: str


class UserBudget(BaseModel):
    """User monthly budget (cost-based)"""
    user_id: str
    monthly_budget: float  # USD
    current_month_spent: float  # USD
    reset_date: str


class UserStats(BaseModel):
    user_id: str
    email: Optional[str] = None
    name: Optional[str] = None
    monthly_budget: float  # Changed from monthly_limit
    current_month_spent: float  # Changed from current_month_tokens
    reset_date: str
    usage_percentage: float


class UpdateLimitRequest(BaseModel):
    monthly_budget: float  # Changed from monthly_limit


class ConfigItem(BaseModel):
    key: str
    value: str


class ConfigResponse(BaseModel):
    default_monthly_budget: float  # Changed from default_monthly_limit


class UpdateConfigRequest(BaseModel):
    default_monthly_budget: float  # Changed from default_monthly_limit


class UsageStat(BaseModel):
    date: str
    total_cost: float  # Changed from total_tokens
    total_tokens: Optional[int] = None  # Keep for backwards compatibility
    model_name: Optional[str] = None


class SyncResponse(BaseModel):
    status: str
    users_total: int
    new_users: int


# Model Pricing models (replaces ModelLimit)
class ModelPricing(BaseModel):
    """Pricing rule for a model"""
    id: int
    model_pattern: str
    input_price_per_1m: float  # USD per 1M tokens
    output_price_per_1m: float  # USD per 1M tokens
    description: Optional[str] = None
    priority: int = 100
    is_active: bool = True
    created_at: str
    updated_at: str


class CreateModelPricing(BaseModel):
    """Create new pricing rule"""
    model_pattern: str
    input_price_per_1m: float
    output_price_per_1m: float
    description: Optional[str] = None
    priority: int = 100


class UpdateModelPricing(BaseModel):
    """Update pricing rule"""
    input_price_per_1m: Optional[float] = None
    output_price_per_1m: Optional[float] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None

