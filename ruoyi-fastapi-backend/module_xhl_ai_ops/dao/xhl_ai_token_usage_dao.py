"""
馨乐惠 AI Token 用量 — DAO
"""
from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.entity.do.xhl_ai_token_usage_do import XhlAiTokenUsage


class XhlAiTokenUsageDao:
    """Token 用量数据访问层"""

    @staticmethod
    async def get_overview(
        query_db: AsyncSession,
        days: int = 30,
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """总览统计（可选按 user_id 过滤）"""
        now = datetime.now()
        today_start = datetime(now.year, now.month, now.day)
        days_ago = now - timedelta(days=days)

        # 公共过滤条件(只算一次,所有子查询共用)
        common_filters = [XhlAiTokenUsage.user_id == user_id] if user_id else []

        def _apply(stmt):
            return stmt.where(*common_filters) if common_filters else stmt

        # 总用量
        total_row = (await query_db.execute(_apply(select(
            func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('total_cost'),
            func.count().label('total_calls'),
            func.count(func.distinct(XhlAiTokenUsage.user_id)).label('active_users'),
        )))).one()
        total_tokens = int(total_row.total_tokens or 0)
        total_cost = float(total_row.total_cost or 0)
        total_calls = int(total_row.total_calls or 0)
        active_users = int(total_row.active_users or 0)

        # 今日用量
        today_row = (await query_db.execute(_apply(
            select(
                func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('tokens'),
                func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost'),
                func.count().label('calls'),
            ).where(XhlAiTokenUsage.created_at >= today_start)
        ))).one()
        today_tokens = int(today_row.tokens or 0)
        today_cost = float(today_row.cost or 0)
        today_calls = int(today_row.calls or 0)

        # 失败率 / 平均耗时（全量）
        status_row = (await query_db.execute(_apply(select(
            func.coalesce(func.sum(func.if_(XhlAiTokenUsage.status == 1, 1, 0)), 0).label('failed'),
            func.coalesce(func.avg(XhlAiTokenUsage.duration_ms), 0).label('avg_dur'),
        )))).one()
        total_failed = int(status_row.failed or 0)
        avg_duration_ms = int(status_row.avg_dur or 0)
        total_failure_rate = round(total_failed / total_calls, 4) if total_calls > 0 else 0

        # 每日趋势（同时返回失败次数 / 平均耗时 / 失败率）
        daily_rows = (await query_db.execute(_apply(select(
            func.date(XhlAiTokenUsage.created_at).label('date'),
            func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.prompt_tokens), 0).label('prompt_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.completion_tokens), 0).label('completion_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
            func.count().label('call_count'),
            func.coalesce(func.sum(func.if_(XhlAiTokenUsage.status == 1, 1, 0)), 0).label('failed_count'),
            func.coalesce(func.avg(XhlAiTokenUsage.duration_ms), 0).label('avg_duration_ms'),
        ).where(XhlAiTokenUsage.created_at >= days_ago)
            .group_by(func.date(XhlAiTokenUsage.created_at))
            .order_by('date')
        ))).all()
        daily_trend = []
        for r in daily_rows:
            call_count = int(r.call_count)
            failed = int(r.failed_count or 0)
            daily_trend.append({
                "date": str(r.date),
                "totalTokens": int(r.total_tokens),
                "promptTokens": int(r.prompt_tokens),
                "completionTokens": int(r.completion_tokens),
                "costCny": float(r.cost_cny),
                "callCount": call_count,
                "failedCount": failed,
                "failureRate": round(failed / call_count, 4) if call_count > 0 else 0,
                "avgDurationMs": int(r.avg_duration_ms or 0),
            })

        # 按模型聚合（限定到 days 范围内）
        model_rows = (await query_db.execute(_apply(select(
            XhlAiTokenUsage.model_code,
            func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
            func.count().label('call_count'),
        ).where(XhlAiTokenUsage.created_at >= days_ago)
            .group_by(XhlAiTokenUsage.model_code)
            .order_by(desc('total_tokens'))
        ))).all()
        by_model = [
            {
                "modelCode": r.model_code,
                "totalTokens": int(r.total_tokens),
                "costCny": float(r.cost_cny),
                "callCount": int(r.call_count),
            }
            for r in model_rows
        ]

        # TOP 用户（限定到 days 范围内）
        user_rows = (await query_db.execute(_apply(select(
            XhlAiTokenUsage.user_id,
            XhlAiTokenUsage.user_nickname,
            func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
            func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
            func.count().label('call_count'),
        ).where(XhlAiTokenUsage.created_at >= days_ago)
            .group_by(XhlAiTokenUsage.user_id, XhlAiTokenUsage.user_nickname)
            .order_by(desc('total_tokens'))
            .limit(10)
        ))).all()
        top_users = [
            {
                "userId": r.user_id,
                "userNickname": r.user_nickname or '',
                "totalTokens": int(r.total_tokens),
                "costCny": float(r.cost_cny),
                "callCount": int(r.call_count),
            }
            for r in user_rows
        ]

        return {
            "totalTokens": total_tokens,
            "totalCostCny": round(total_cost, 4),
            "totalCalls": total_calls,
            "activeUsers": active_users,
            "todayTokens": today_tokens,
            "todayCostCny": round(today_cost, 4),
            "todayCalls": today_calls,
            # 新增的运维核心指标
            "totalFailedCount": total_failed,
            "totalFailureRate": total_failure_rate,
            "avgDurationMs": avg_duration_ms,
            "dailyTrend": daily_trend,
            "byModel": by_model,
            "topUsers": top_users,
        }

    @staticmethod
    async def get_daily_trend(
        query_db: AsyncSession,
        days: int = 30,
    ) -> list[dict[str, Any]]:
        """每日趋势"""
        days_ago = datetime.now() - timedelta(days=days)
        rows = (
            await query_db.execute(
                select(
                    func.date(XhlAiTokenUsage.created_at).label('date'),
                    func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.prompt_tokens), 0).label('prompt_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.completion_tokens), 0).label('completion_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
                    func.count().label('call_count'),
                )
                .where(XhlAiTokenUsage.created_at >= days_ago)
                .group_by(func.date(XhlAiTokenUsage.created_at))
                .order_by('date')
            )
        ).all()
        return [
            {
                "date": str(r.date),
                "totalTokens": int(r.total_tokens),
                "promptTokens": int(r.prompt_tokens),
                "completionTokens": int(r.completion_tokens),
                "costCny": float(r.cost_cny),
                "callCount": int(r.call_count),
            }
            for r in rows
        ]

    @staticmethod
    async def get_conversation_aggregate(
        query_db: AsyncSession,
        conversation_id: str,
    ) -> dict[str, Any]:
        """按会话聚合 token/费用/调用,用于在 chatLog 详情展示"""
        row = (
            await query_db.execute(
                select(
                    func.coalesce(func.sum(XhlAiTokenUsage.total_tokens), 0).label('total_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.prompt_tokens), 0).label('prompt_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.completion_tokens), 0).label('completion_tokens'),
                    func.coalesce(func.sum(XhlAiTokenUsage.cost_cny), 0).label('cost_cny'),
                    func.count().label('call_count'),
                    func.coalesce(func.sum(XhlAiTokenUsage.duration_ms), 0).label('total_duration_ms'),
                ).where(XhlAiTokenUsage.conversation_id == conversation_id)
            )
        ).one()
        return {
            "totalTokens": int(row.total_tokens or 0),
            "promptTokens": int(row.prompt_tokens or 0),
            "completionTokens": int(row.completion_tokens or 0),
            "costCny": float(row.cost_cny or 0),
            "callCount": int(row.call_count or 0),
            "totalDurationMs": int(row.total_duration_ms or 0),
        }
