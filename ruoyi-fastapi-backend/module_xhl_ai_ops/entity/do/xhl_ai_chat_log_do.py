"""
馨乐惠 AI 对话日志 — SQLAlchemy 模型

注意：表名加 `xhl_` 前缀避免与 RuoYi sys_ 表冲突
"""
from datetime import datetime

from sqlalchemy import JSON, BigInteger, Column, DateTime, Index, Integer, String, Text
from config.database import Base


class XhlAiChatSession(Base):
    """AI 对话会话（admin 视角）

    复用我们后端 PG 库里的 xhl_sessions 表的语义（conversation_id/user_id），
    这里是 RuoYi MySQL 库的镜像，方便 admin 直接在 RuoYi 后台查询。
    """

    __tablename__ = 'xhl_ai_chat_session'
    __table_args__ = {'comment': '馨乐惠 AI 对话会话（admin 视角）'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    conversation_id = Column(String(64), nullable=False, server_default="''", comment='业务会话ID')
    user_id = Column(String(64), nullable=False, server_default="''", index=True, comment='用户ID（mock_xxx / wx_xxx）')
    user_nickname = Column(String(64), nullable=True, server_default="''", comment='用户昵称（快照）')
    title = Column(String(256), nullable=True, server_default="'新对话'", comment='会话标题')
    scene = Column(String(32), nullable=True, server_default="'default'", comment='场景（default/compare 等）')
    message_count = Column(Integer, nullable=True, server_default='0', comment='消息数')
    first_message = Column(String(512), nullable=True, server_default="''", comment='首条消息（搜索/预览用）')
    last_message_at = Column(DateTime, nullable=True, default=datetime.now, comment='最后消息时间')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    idx_user_id = Index('idx_xhl_ai_chat_session_uid', user_id)
    idx_last_msg = Index('idx_xhl_ai_chat_session_lmt', last_message_at)
    idx_conv_id = Index('idx_xhl_ai_chat_session_cid', conversation_id, unique=True)


class XhlAiChatMessage(Base):
    """AI 对话消息"""

    __tablename__ = 'xhl_ai_chat_message'
    __table_args__ = {'comment': '馨乐惠 AI 对话消息'}

    id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='主键')
    conversation_id = Column(String(64), nullable=False, server_default="''", index=True, comment='业务会话ID')
    role = Column(String(16), nullable=False, server_default="'user'", comment='角色：user / assistant / system')
    content = Column(Text, nullable=True, comment='消息内容')
    product_ids = Column(JSON, nullable=True, comment='推荐商品ID列表（assistant 消息专用）')
    raw_events = Column(JSON, nullable=True, comment='原始事件链')
    token_usage = Column(JSON, nullable=True, comment='Token 用量 {prompt, completion, total}')
    duration_ms = Column(Integer, nullable=True, server_default='0', comment='响应耗时（毫秒）')
    created_at = Column(DateTime, nullable=True, default=datetime.now, index=True, comment='创建时间')

    idx_session = Index('idx_xhl_ai_chat_msg_sid', conversation_id, created_at)
