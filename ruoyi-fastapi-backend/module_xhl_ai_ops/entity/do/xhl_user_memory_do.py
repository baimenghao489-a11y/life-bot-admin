"""
馨乐惠 用户长期记忆 — SQLAlchemy 模型
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Column, DateTime, Index, Integer, Numeric, String, Text
from config.database import Base


class XhlUserMemory(Base):
    """用户长期记忆（per-user key-value 形式）"""

    __tablename__ = 'xhl_user_memory'
    __table_args__ = {'comment': '馨乐惠 用户长期记忆'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    user_id = Column(String(64), nullable=False, server_default="''", comment='用户ID')
    memory_key = Column(String(64), nullable=False, server_default="''", comment='记忆键')
    memory_value = Column(Text, nullable=True, comment='记忆值')
    category = Column(String(32), nullable=True, server_default="'profile'", comment='分类')
    source = Column(String(32), nullable=False, server_default="'manual'", comment='来源')
    confidence = Column(Numeric(3, 2), nullable=False, server_default='1.00', comment='置信度')
    is_active = Column(Integer, nullable=False, server_default='1', comment='是否生效')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    idx_user_key = Index('idx_xhl_memory_user_key', user_id, memory_key, unique=True)
    idx_user = Index('idx_xhl_memory_user', user_id)
    idx_category = Index('idx_xhl_memory_category', category)
