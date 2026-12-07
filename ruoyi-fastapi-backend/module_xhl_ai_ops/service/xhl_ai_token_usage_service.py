"""
馨乐惠 AI Token 用量 — Service 层
"""
from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.dao.xhl_ai_token_usage_dao import XhlAiTokenUsageDao


class XhlAiTokenUsageService:
    """Token 用量服务"""

    @staticmethod
    async def get_overview_services(
        query_db: AsyncSession,
        days: int = 30,
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """总览统计（包含趋势、模型、TOP 用户）"""
        return await XhlAiTokenUsageDao.get_overview(query_db, days=days, user_id=user_id)

    @staticmethod
    async def get_daily_trend_services(
        query_db: AsyncSession,
        days: int = 30,
    ) -> list[dict[str, Any]]:
        """每日趋势"""
        return await XhlAiTokenUsageDao.get_daily_trend(query_db, days=days)
