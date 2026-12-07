"""
馨乐惠 用户长期记忆 — Pydantic VO
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class XhlUserMemoryModel(BaseModel):
    """记忆"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = None
    user_id: str
    memory_key: str
    memory_value: str
    category: str = "profile"
    source: str = "manual"
    confidence: float = 1.0
    is_active: int = 1
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class XhlUserMemoryExtractRequest(BaseModel):
    """从对话提取记忆的请求"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    user_id: str
    messages: list[str] = Field(default_factory=list, description='对话消息列表（user/assistant 混合）')
