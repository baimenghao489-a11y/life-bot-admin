"""
馨乐惠 AI Token 用量 — Controller

端点：
- GET /xhl/ai/token/overview    总览（带趋势/模型/TOP 用户）
- GET /xhl/ai/token/daily       每日趋势
"""
from fastapi import Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from module_xhl_ai_ops.service.xhl_ai_token_usage_service import XhlAiTokenUsageService
from utils.response_util import ResponseUtil


xhl_ai_token_usage_controller = APIRouterPro(
    prefix='/xhl/ai/token',
    order_num=21,
    tags=['XHL-AI Token 用量'],
    dependencies=[PreAuthDependency()],
)


@xhl_ai_token_usage_controller.get(
    '/overview',
    summary='Token 用量总览',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:token:overview')],
)
async def get_token_overview(
    request: Request,
    days: int = Query(default=30, ge=1, le=365, description='统计天数'),
    user_id: str | None = Query(default=None, description='按用户ID筛选（来自 chatLog 跳转）'),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    overview = await XhlAiTokenUsageService.get_overview_services(query_db, days=days, user_id=user_id)
    return ResponseUtil.success(data=overview)


@xhl_ai_token_usage_controller.get(
    '/daily',
    summary='Token 每日趋势',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:token:list')],
)
async def get_token_daily(
    request: Request,
    days: int = Query(default=30, ge=1, le=365),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    trend = await XhlAiTokenUsageService.get_daily_trend_services(query_db, days=days)
    return ResponseUtil.success(data=trend)
