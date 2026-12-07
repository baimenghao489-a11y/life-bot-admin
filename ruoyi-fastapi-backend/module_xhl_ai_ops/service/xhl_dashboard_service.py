"""
馨乐惠 实时监控看板 — Service 层
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.dao.xhl_ai_chat_log_dao import XhlAiChatSessionDao
from module_xhl_ai_ops.dao.xhl_ai_token_usage_dao import XhlAiTokenUsageDao
from module_xhl_ai_ops.entity.do.xhl_ai_chat_log_do import XhlAiChatMessage, XhlAiChatSession
from module_xhl_ai_ops.entity.do.xhl_ai_token_usage_do import XhlAiTokenUsage
from utils.cache_short import cached_get_or_set


def _dashboard_cache_key(days: int) -> str:
    return f'xhl:dashboard:overview:days={days}'


# 看板缓存 TTL(与前端 30s 自动刷新一致)
DASHBOARD_CACHE_TTL = 30


class XhlDashboardService:
    """看板服务（聚合多表数据）"""

    @staticmethod
    async def get_overview_services(
        query_db: AsyncSession,
        redis: Any | None = None,
        days: int = 7,
    ) -> dict[str, Any]:
        """总览大屏数据(30s 短缓存,按 days 隔离)

        :param days: 累计/长度分布/最近活动 范围,1=仅今日(默认 7)
        """
        async def _load():
            return await XhlDashboardService._query_overview(query_db, days)
        return await cached_get_or_set(redis, _dashboard_cache_key(days), DASHBOARD_CACHE_TTL, _load)

    @staticmethod
    async def _query_overview(query_db: AsyncSession, days: int) -> dict[str, Any]:
        """真实聚合查询(无缓存)"""
        now = datetime.now()
        today_start = datetime(now.year, now.month, now.day)
        last_24h = now - timedelta(hours=24)
        last_1h = now - timedelta(hours=1)
        period_start = now - timedelta(days=days)

        # ── 今日 ──
        today_sessions = (await query_db.execute(
            select(func.count()).select_from(XhlAiChatSession)
            .where(XhlAiChatSession.last_message_at >= today_start)
        )).scalar() or 0

        today_messages = (await query_db.execute(
            select(func.count()).select_from(XhlAiChatMessage)
            .where(XhlAiChatMessage.created_at >= today_start)
        )).scalar() or 0

        today_tokens = (await query_db.execute(
            select(func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0))
            .where(XhlAiTokenUsage.created_at >= today_start)
        )).scalar() or 0
        today_cost = (await query_db.execute(
            select(func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0))
            .where(XhlAiTokenUsage.created_at >= today_start)
        )).scalar() or 0

        # ── 近 N 天累计(替代旧"全量累计") ──
        period_sessions = (await query_db.execute(
            select(func.count()).select_from(XhlAiChatSession)
            .where(XhlAiChatSession.last_message_at >= period_start)
        )).scalar() or 0
        period_users = (await query_db.execute(
            select(func.count(func.distinct(XhlAiChatSession.user_id)))
            .where(XhlAiChatSession.last_message_at >= period_start)
        )).scalar() or 0
        period_tokens = (await query_db.execute(
            select(func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0))
            .where(XhlAiTokenUsage.created_at >= period_start)
        )).scalar() or 0
        period_cost = (await query_db.execute(
            select(func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0))
            .where(XhlAiTokenUsage.created_at >= period_start)
        )).scalar() or 0

        # ── 24h 在线（last_message_at 在 24h 内） ──
        online_users_24h = (await query_db.execute(
            select(func.count(func.distinct(XhlAiChatSession.user_id)))
            .where(XhlAiChatSession.last_message_at >= last_24h)
        )).scalar() or 0

        active_users_1h = (await query_db.execute(
            select(func.count(func.distinct(XhlAiChatSession.user_id)))
            .where(XhlAiChatSession.last_message_at >= last_1h)
        )).scalar() or 0

        # ── 24h 每小时消息趋势(固定 24h,与 days 解耦) ──
        hourly_rows = (await query_db.execute(
            select(
                func.date_format(XhlAiChatMessage.created_at, '%Y-%m-%d %H:00').label('hour'),
                func.count().label('count'),
            )
            .where(XhlAiChatMessage.created_at >= last_24h)
            .group_by('hour')
            .order_by('hour')
        )).all()
        hourly_trend = [{"hour": r.hour, "count": r.count} for r in hourly_rows]

        # ── AI 回复长度分布(按 days 过滤) ──
        recent_assistant_msgs = (await query_db.execute(
            select(XhlAiChatMessage.content)
            .where(XhlAiChatMessage.role == 'assistant')
            .where(XhlAiChatMessage.created_at >= period_start)
            .order_by(desc(XhlAiChatMessage.created_at))
            .limit(500)
        )).scalars().all()
        length_buckets = {"<50字": 0, "50-200字": 0, "200-500字": 0, ">500字": 0}
        for m in recent_assistant_msgs:
            n = len(m or '')
            if n < 50: length_buckets["<50字"] += 1
            elif n < 200: length_buckets["50-200字"] += 1
            elif n < 500: length_buckets["200-500字"] += 1
            else: length_buckets[">500字"] += 1

        # ── 最近 10 条对话(按 days 过滤) ──
        recent_sessions = (await query_db.execute(
            select(XhlAiChatSession)
            .where(XhlAiChatSession.last_message_at >= period_start)
            .order_by(desc(XhlAiChatSession.last_message_at))
            .limit(10)
        )).scalars().all()
        recent_activity = [
            {
                "conversationId": s.conversation_id,
                "userId": s.user_id,
                "userNickname": s.user_nickname,
                "title": s.title,
                "messageCount": s.message_count,
                "lastMessageAt": s.last_message_at.isoformat() if s.last_message_at else None,
            }
            for s in recent_sessions
        ]

        return {
            "days": days,
            "today": {
                "sessions": today_sessions,
                "messages": today_messages,
                "tokens": int(today_tokens),
                "costCny": round(float(today_cost), 4),
            },
            # 累计(原 total) 改为 period,语义为"近 N 天累计"
            "period": {
                "sessions": period_sessions,
                "users": period_users,
                "tokens": int(period_tokens),
                "costCny": round(float(period_cost), 4),
            },
            "active": {
                "online24h": online_users_24h,
                "active1h": active_users_1h,
            },
            "hourlyTrend": hourly_trend,
            "lengthBuckets": length_buckets,
            "recentActivity": recent_activity,
        }
