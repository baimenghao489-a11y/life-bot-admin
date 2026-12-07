"""
馨乐惠 商品知识库 — Pydantic VO
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class XhlProductModel(BaseModel):
    """商品"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = None
    sku_id: str = Field(..., description='SKU')
    name: str = Field(..., description='商品名')
    brand: str = ""
    category: str = ""
    sub_category: str = ""
    price: float = 0
    original_price: float = 0
    image_url: str = ""
    description: str = ""
    tags: str = ""
    target_audience: str = ""
    status: int = 1
    is_featured: int = 0
    vector_synced_at: Optional[datetime] = None
    vector_sync_status: int = 0
    view_count: int = 0
    recommend_count: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class XhlProductPageQueryModel(BaseModel):
    """商品分页查询"""
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    page_num: int = 1
    page_size: int = 20
    sku_id: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    status: Optional[int] = None
    keyword: Optional[str] = None
