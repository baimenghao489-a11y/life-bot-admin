"""
馨乐惠 商品知识库 — SQLAlchemy 模型
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Column, DateTime, Index, Integer, Numeric, String, Text
from config.database import Base


class XhlProduct(Base):
    """商品知识库"""

    __tablename__ = 'xhl_product'
    __table_args__ = {'comment': '馨乐惠 商品知识库'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    sku_id = Column(String(64), nullable=False, server_default="''", comment='商品 SKU')
    name = Column(String(256), nullable=False, server_default="''", comment='商品名')
    brand = Column(String(128), nullable=True, server_default="''", comment='品牌')
    category = Column(String(64), nullable=True, server_default="''", comment='品类一级')
    sub_category = Column(String(64), nullable=True, server_default="''", comment='品类二级')
    price = Column(Numeric(10, 2), nullable=True, server_default='0', comment='价格')
    original_price = Column(Numeric(10, 2), nullable=True, server_default='0', comment='原价')
    image_url = Column(String(512), nullable=True, server_default="''", comment='主图 URL')
    description = Column(Text, nullable=True, comment='描述')
    tags = Column(String(512), nullable=True, server_default="''", comment='标签')
    target_audience = Column(String(128), nullable=True, server_default="''", comment='目标人群')
    status = Column(Integer, nullable=False, server_default='1', comment='0=下架 1=上架')
    is_featured = Column(Integer, nullable=False, server_default='0', comment='是否精选')
    vector_synced_at = Column(DateTime, nullable=True, comment='最后一次同步到向量库')
    vector_sync_status = Column(Integer, nullable=False, server_default='0', comment='0=未 1=中 2=完成 3=失败')
    view_count = Column(Integer, nullable=False, server_default='0', comment='浏览次数')
    recommend_count = Column(Integer, nullable=False, server_default='0', comment='AI 推荐次数')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    idx_sku = Index('idx_xhl_product_sku', sku_id, unique=True)
    idx_cat = Index('idx_xhl_product_cat', category, sub_category)
    idx_status = Index('idx_xhl_product_status', status)
    idx_sync = Index('idx_xhl_product_sync', vector_sync_status)
