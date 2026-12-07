"""
馨乐惠 用户标签 — Pydantic VO
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class XhlUserTagModel(BaseModel):
    """标签"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = None
    name: str = Field(..., max_length=64)
    color: str = "#409EFF"
    category: str = "user"
    description: str = ""
    is_system: int = 0
    created_at: Optional[datetime] = None


class XhlUserTagRelModel(BaseModel):
    """用户-标签关联"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = None
    user_id: str
    tag_id: int
    source: str = "manual"
    confidence: float = 1.0
    created_at: Optional[datetime] = None


class XhlUserTagStatItem(BaseModel):
    """标签分布"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    tag_id: int
    tag_name: str
    color: str
    category: str
    user_count: int


class XhlUserTagUserItem(BaseModel):
    """某标签下的用户"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    user_id: str
    source: str
    confidence: float
    tagged_at: Optional[datetime] = None
