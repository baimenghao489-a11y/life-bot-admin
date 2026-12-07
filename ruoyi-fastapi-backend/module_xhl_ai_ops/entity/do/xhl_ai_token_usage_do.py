"""
馨乐惠 AI Token 用量 — SQLAlchemy 模型
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Column, DateTime, Index, Integer, Numeric, String
from config.database import Base


class XhlAiTokenUsage(Base):
    """AI Token 用量记录（每次 AI 调用一行）"""

    __tablename__ = 'xhl_ai_token_usage'
    __table_args__ = {'comment': '馨乐惠 AI Token 用量'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    conversation_id = Column(String(64), nullable=False, server_default="''", comment='业务会话ID')
    message_id = Column(BigInteger, nullable=True, comment='关联消息 ID')
    user_id = Column(String(64), nullable=False, server_default="''", comment='用户ID')
    user_nickname = Column(String(64), nullable=True, server_default="''", comment='用户昵称')
    model_code = Column(String(64), nullable=False, server_default="''", comment='模型标识')
    provider = Column(String(32), nullable=False, server_default="'ark'", comment='厂商')
    prompt_tokens = Column(Integer, nullable=False, server_default='0', comment='输入 token')
    completion_tokens = Column(Integer, nullable=False, server_default='0', comment='输出 token')
    total_tokens = Column(Integer, nullable=False, server_default='0', comment='总 token')
    cost_cny = Column(Numeric(10, 4), nullable=False, server_default='0', comment='折算费用（元）')
    status = Column(Integer, nullable=False, server_default='0', comment='0=成功 1=失败')
    duration_ms = Column(Integer, nullable=False, server_default='0', comment='响应耗时')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')

    idx_created = Index('idx_xhl_token_created', created_at)
    idx_user = Index('idx_xhl_token_user', user_id, created_at)
    idx_model = Index('idx_xhl_token_model', model_code, created_at)
    idx_conv = Index('idx_xhl_token_conv', conversation_id)
