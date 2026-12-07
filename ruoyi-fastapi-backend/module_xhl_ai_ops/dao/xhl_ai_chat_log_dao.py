"""
馨乐惠 AI 对话日志 — DAO
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.entity.do.xhl_ai_chat_log_do import XhlAiChatMessage, XhlAiChatSession
from module_xhl_ai_ops.entity.do.xhl_ai_token_usage_do import XhlAiTokenUsage


class XhlAiChatSessionDao:
    """会话数据访问层"""

    @staticmethod
    async def get_session_list(
        query_db: AsyncSession,
        page_num: int = 1,
        page_size: int = 20,
        user_id: str | None = None,
        keyword: str | None = None,
        begin_time: str | None = None,
        end_time: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """分页查询会话列表(LEFT JOIN token_usage,一次性返回 token/费用)

        Returns: (列表[dict], 总数)
        """
        # 构造 WHERE
        where_clauses = []
        if user_id:
            where_clauses.append(XhlAiChatSession.user_id == user_id)
        if keyword:
            like = f"%{keyword}%"
            where_clauses.append(
                or_(
                    XhlAiChatSession.title.like(like),
                    XhlAiChatSession.first_message.like(like),
                )
            )
        if begin_time:
            try:
                bt = datetime.strptime(begin_time, "%Y-%m-%d")
                where_clauses.append(XhlAiChatSession.last_message_at >= bt)
            except ValueError:
                pass
        if end_time:
            try:
                et = datetime.strptime(end_time, "%Y-%m-%d")
                # end 包含当天，加 1 天
                from datetime import timedelta
                where_clauses.append(XhlAiChatSession.last_message_at < et + timedelta(days=1))
            except ValueError:
                pass

        # 总数(单独查)
        count_stmt = select(func.count()).select_from(XhlAiChatSession)
        if where_clauses:
            count_stmt = count_stmt.where(and_(*where_clauses))
        total = (await query_db.execute(count_stmt)).scalar() or 0

        # 列表 LEFT JOIN token_usage 聚合
        # 用 OUTER + GROUP BY 一次性拿会话 + 累计 token/费用
        agg = (
            select(
                XhlAiTokenUsage.conversation_id.label('cid'),
                func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
                func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
                func.count().label('call_count'),
            )
            .group_by(XhlAiTokenUsage.conversation_id)
            .subquery()
        )
        stmt = (
            select(
                XhlAiChatSession,
                agg.c.total_tokens,
                agg.c.cost_cny,
                agg.c.call_count,
            )
            .outerjoin(agg, agg.c.cid == XhlAiChatSession.conversation_id)
        )
        if where_clauses:
            stmt = stmt.where(and_(*where_clauses))
        stmt = stmt.order_by(desc(XhlAiChatSession.last_message_at))
        stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
        rows = (await query_db.execute(stmt)).all()

        # 序列化(已带 token/cost)
        sessions: list[dict[str, Any]] = []
        for r in rows:
            s = r[0]
            sessions.append({
                "id": s.id,
                "conversationId": s.conversation_id,
                "userId": s.user_id,
                "userNickname": s.user_nickname,
                "title": s.title,
                "scene": s.scene,
                "messageCount": s.message_count,
                "firstMessage": s.first_message,
                "lastMessageAt": s.last_message_at.isoformat() if s.last_message_at else None,
                "createdAt": s.created_at.isoformat() if s.created_at else None,
                "totalTokens": int(r.total_tokens or 0),
                "costCny": float(r.cost_cny or 0),
                "callCount": int(r.call_count or 0),
            })

        return sessions, total

    @staticmethod
    async def get_session_by_id(query_db: AsyncSession, conversation_id: str) -> XhlAiChatSession | None:
        """按 conversation_id 查单个会话"""
        stmt = select(XhlAiChatSession).where(XhlAiChatSession.conversation_id == conversation_id)
        result = await query_db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def delete_session(query_db: AsyncSession, conversation_id: str) -> bool:
        """删除会话 + 关联消息"""
        sess = await XhlAiChatSessionDao.get_session_by_id(query_db, conversation_id)
        if not sess:
            return False

        # 删消息
        msg_stmt = select(XhlAiChatMessage).where(XhlAiChatMessage.conversation_id == conversation_id)
        msgs = (await query_db.execute(msg_stmt)).scalars().all()
        for m in msgs:
            await query_db.delete(m)

        # 删 session
        await query_db.delete(sess)
        await query_db.commit()
        return True

    @staticmethod
    async def delete_sessions_batch(query_db: AsyncSession, conversation_ids: list[str]) -> int:
        """批量删除会话 + 关联消息（一次事务）

        Returns: 实际成功删除的会话数
        """
        if not conversation_ids:
            return 0

        # 用 in_ 一次性取出会话
        sess_stmt = select(XhlAiChatSession).where(
            XhlAiChatSession.conversation_id.in_(conversation_ids)
        )
        sessions = (await query_db.execute(sess_stmt)).scalars().all()
        if not sessions:
            return 0

        # 一次性查出所有关联消息
        valid_ids = [s.conversation_id for s in sessions]
        msg_stmt = select(XhlAiChatMessage).where(
            XhlAiChatMessage.conversation_id.in_(valid_ids)
        )
        msgs = (await query_db.execute(msg_stmt)).scalars().all()
        for m in msgs:
            await query_db.delete(m)

        for s in sessions:
            await query_db.delete(s)

        await query_db.commit()
        return len(sessions)

    @staticmethod
    async def get_overview_stats(query_db: AsyncSession) -> dict[str, Any]:
        """AI 对话总览统计"""
        total_sessions = (await query_db.execute(select(func.count()).select_from(XhlAiChatSession))).scalar() or 0
        total_messages = (await query_db.execute(select(func.count()).select_from(XhlAiChatMessage))).scalar() or 0
        distinct_users = (await query_db.execute(
            select(func.count(func.distinct(XhlAiChatSession.user_id)))
        )).scalar() or 0

        # 最近 7 天每天的消息数
        from datetime import timedelta
        seven_days_ago = datetime.now() - timedelta(days=7)
        daily_stmt = (
            select(
                func.date(XhlAiChatMessage.created_at).label('date'),
                func.count().label('count'),
            )
            .where(XhlAiChatMessage.created_at >= seven_days_ago)
            .group_by(func.date(XhlAiChatMessage.created_at))
            .order_by('date')
        )
        daily_rows = (await query_db.execute(daily_stmt)).all()
        daily_trend = [{"date": str(r.date), "count": r.count} for r in daily_rows]

        return {
            "totalSessions": total_sessions,
            "totalMessages": total_messages,
            "distinctUsers": distinct_users,
            "dailyTrend": daily_trend,
        }


class XhlAiChatMessageDao:
    """消息数据访问层"""

    @staticmethod
    async def get_messages_by_conversation(
        query_db: AsyncSession,
        conversation_id: str,
        limit: int = 500,
    ) -> list[XhlAiChatMessage]:
        """获取某会话的所有消息（按时间正序）"""
        stmt = (
            select(XhlAiChatMessage)
            .where(XhlAiChatMessage.conversation_id == conversation_id)
            .order_by(XhlAiChatMessage.created_at.asc())
            .limit(limit)
        )
        result = await query_db.execute(stmt)
        return list(result.scalars().all())
