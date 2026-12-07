"""
馨乐惠 AI Token 用量 — Pydantic VO
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class XhlAiTokenUsageModel(BaseModel):
    """单条 Token 用量记录"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = Field(default=None)
    conversation_id: str
    user_id: str
    user_nickname: str = ""
    model_code: str
    provider: str = "ark"
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_cny: float = 0
    status: int = 0
    duration_ms: int = 0
    created_at: Optional[datetime] = None


class DailyUsageItem(BaseModel):
    """每日用量"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    date: str
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    cost_cny: float
    call_count: int


class ModelUsageItem(BaseModel):
    """按模型用量"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    model_code: str
    total_tokens: int
    cost_cny: float
    call_count: int


class UserUsageItem(BaseModel):
    """按用户用量 TOP"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    user_id: str
    user_nickname: str = ""
    total_tokens: int
    cost_cny: float
    call_count: int


class TokenOverviewModel(BaseModel):
    """总览统计"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    total_tokens: int = 0
    total_cost_cny: float = 0
    total_calls: int = 0
    today_tokens: int = 0
    today_cost_cny: float = 0
    today_calls: int = 0
    active_users: int = 0
    daily_trend: list[DailyUsageItem] = []
    by_model: list[ModelUsageItem] = []
    top_users: list[UserUsageItem] = []
