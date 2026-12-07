"""
馨乐惠 用户标签 — SQLAlchemy 模型
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Column, DateTime, Index, Integer, Numeric, String
from config.database import Base


class XhlUserTag(Base):
    """用户标签定义"""

    __tablename__ = 'xhl_user_tag'
    __table_args__ = {'comment': '馨乐惠 用户标签定义'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    name = Column(String(64), nullable=False, server_default="''", comment='标签名')
    color = Column(String(16), nullable=False, server_default="'#409EFF'", comment='颜色')
    category = Column(String(32), nullable=True, server_default="'user'", comment='分类')
    description = Column(String(256), nullable=True, server_default="''", comment='说明')
    is_system = Column(Integer, nullable=False, server_default='0', comment='是否系统预设')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')

    idx_name = Index('idx_xhl_user_tag_name', name, unique=True)


class XhlUserTagRel(Base):
    """用户-标签关联"""

    __tablename__ = 'xhl_user_tag_rel'
    __table_args__ = {'comment': '馨乐惠 用户-标签关联'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    user_id = Column(String(64), nullable=False, server_default="''", comment='用户ID')
    tag_id = Column(BigInteger, nullable=False, server_default='0', comment='标签ID')
    source = Column(String(32), nullable=False, server_default="'manual'", comment='来源 manual/auto/ai')
    confidence = Column(Numeric(3, 2), nullable=False, server_default='1.00', comment='置信度 0-1')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='打标时间')

    idx_user_tag = Index('idx_xhl_user_tag_rel', user_id, tag_id, unique=True)
    idx_tag = Index('idx_xhl_user_tag_rel_tag', tag_id)
