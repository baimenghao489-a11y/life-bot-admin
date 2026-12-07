"""
馨乐惠 监控看板 — Controller

端点：
- GET /xhl/ai/dashboard/overview    总览（一次拿所有数据）
"""
from fastapi import Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from module_xhl_ai_ops.service.xhl_dashboard_service import XhlDashboardService
from utils.response_util import ResponseUtil


xhl_dashboard_controller = APIRouterPro(
    prefix='/xhl/ai/dashboard',
    order_num=19,  # 排最前
    tags=['XHL-监控看板'],
    dependencies=[PreAuthDependency()],
)


@xhl_dashboard_controller.get(
    '/overview',
    summary='监控看板总览',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:dashboard:view')],
)
async def get_dashboard_overview(
    request: Request,
    days: int = Query(default=7, ge=1, le=365, description='累计/分布范围天数'),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    # 看板 30s 刷新,后端用 Redis 短缓存避免每次 8 次 SQL
    redis = getattr(request.app.state, 'redis', None)
    data = await XhlDashboardService.get_overview_services(query_db, redis=redis, days=days)
    return ResponseUtil.success(data=data)
