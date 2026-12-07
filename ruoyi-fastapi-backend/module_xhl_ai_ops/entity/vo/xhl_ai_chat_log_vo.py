"""
馨乐惠 AI 对话日志 — Pydantic VO
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class XhlAiChatSessionModel(BaseModel):
    """会话模型"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = Field(default=None, description='主键')
    conversation_id: str = Field(..., description='业务会话ID')
    user_id: str = Field(..., description='用户ID')
    user_nickname: str = Field(default='', description='用户昵称')
    title: str = Field(default='新对话', description='会话标题')
    scene: str = Field(default='default', description='场景')
    message_count: int = Field(default=0, description='消息数')
    first_message: str = Field(default='', description='首条消息')
    last_message_at: Optional[datetime] = Field(default=None, description='最后消息时间')
    created_at: Optional[datetime] = Field(default=None, description='创建时间')


class XhlAiChatMessageModel(BaseModel):
    """消息模型"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = Field(default=None, description='主键')
    conversation_id: str = Field(..., description='会话ID')
    role: str = Field(..., description='角色')
    content: str = Field(default='', description='内容')
    product_ids: list[str] = Field(default_factory=list, description='推荐商品ID')
    token_usage: Optional[dict[str, Any]] = Field(default=None, description='Token 用量')
    duration_ms: int = Field(default=0, description='响应耗时')
    created_at: Optional[datetime] = Field(default=None, description='创建时间')


class XhlAiChatSessionPageQueryModel(BaseModel):
    """会话分页查询"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    page_num: int = Field(default=1, ge=1, description='页码')
    page_size: int = Field(default=20, ge=1, le=200, description='每页条数')
    user_id: Optional[str] = Field(default=None, description='按用户ID筛选')
    keyword: Optional[str] = Field(default=None, description='按首条消息/标题模糊搜索')
    begin_time: Optional[str] = Field(default=None, description='起始时间 YYYY-MM-DD')
    end_time: Optional[str] = Field(default=None, description='结束时间 YYYY-MM-DD')
