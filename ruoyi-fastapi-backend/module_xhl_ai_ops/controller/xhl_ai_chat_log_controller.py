"""
馨乐惠 AI 对话日志 — Controller

端点：
- GET    /xhl/ai/chat/session/list          分页查询
- GET    /xhl/ai/chat/session/{id}         会话详情（含消息）
- DELETE /xhl/ai/chat/session/{id}         删除会话
- GET    /xhl/ai/chat/overview              总览统计

注册方式：由 RuoYi 的 auto_register_routers 自动发现
"""
from typing import Annotated

from fastapi import Body, Path, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from common.vo import PageResponseModel, ResponseBaseModel
from module_xhl_ai_ops.service.xhl_ai_chat_log_service import XhlAiChatLogService
from utils.response_util import ResponseUtil


xhl_ai_chat_log_controller = APIRouterPro(
    prefix='/xhl/ai/chat',
    order_num=20,
    tags=['XHL-AI对话日志'],
    dependencies=[PreAuthDependency()],
)


@xhl_ai_chat_log_controller.get(
    '/session/list',
    summary='AI 对话会话分页查询',
    response_model=PageResponseModel,
    dependencies=[UserInterfaceAuthDependency('xhl:ai:chat:list')],
)
async def get_ai_chat_session_list(
    request: Request,
    # 同时支持 pageNum/pageSize(前端)和 page_num/page_size(规范)两种命名
    page_num: int = Query(default=1, ge=1, description='页码', alias='pageNum'),
    page_size: int = Query(default=20, ge=1, le=200, description='每页', alias='pageSize'),
    user_id: str | None = Query(default=None, description='按用户ID筛选', alias='userId'),
    keyword: str | None = Query(default=None, description='按标题/首条消息模糊搜索'),
    begin_time: str | None = Query(default=None, description='起始时间 YYYY-MM-DD', alias='beginTime'),
    end_time: str | None = Query(default=None, description='结束时间 YYYY-MM-DD', alias='endTime'),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlAiChatLogService.get_session_list_services(query_db, {
        "page_num": page_num,
        "page_size": page_size,
        "user_id": user_id,
        "keyword": keyword,
        "begin_time": begin_time,
        "end_time": end_time,
    })
    return ResponseUtil.success(data=result)


@xhl_ai_chat_log_controller.get(
    '/session/{conversation_id}',
    summary='AI 对话会话详情',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:chat:query')],
)
async def get_ai_chat_session_detail(
    request: Request,
    conversation_id: Annotated[str, Path(description='业务会话ID')],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    detail = await XhlAiChatLogService.get_session_detail_services(query_db, conversation_id)
    if not detail:
        return ResponseUtil.failure(msg="会话不存在")
    return ResponseUtil.success(data=detail)


@xhl_ai_chat_log_controller.delete(
    '/session/{conversation_id}',
    summary='删除 AI 对话会话',
    response_model=ResponseBaseModel,
    dependencies=[UserInterfaceAuthDependency('xhl:ai:chat:remove')],
)
async def delete_ai_chat_session(
    request: Request,
    conversation_id: Annotated[str, Path(description='业务会话ID')],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    ok = await XhlAiChatLogService.delete_session_services(query_db, conversation_id)
    if not ok:
        return ResponseUtil.failure(msg="会话不存在")
    return ResponseUtil.success(msg="删除成功")


@xhl_ai_chat_log_controller.delete(
    '/session/batch',
    summary='批量删除 AI 对话会话',
    response_model=ResponseBaseModel,
    dependencies=[UserInterfaceAuthDependency('xhl:ai:chat:remove')],
)
async def delete_ai_chat_session_batch(
    request: Request,
    payload: Annotated[dict, Body(description='{"conversationIds": ["...", "..."]}')],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    """一次事务内批量删除,避免 N+1。"""
    ids = payload.get('conversationIds') or []
    if not isinstance(ids, list) or not ids:
        return ResponseUtil.failure(msg="conversationIds 不能为空")
    # 上限保护,避免误传大列表
    if len(ids) > 500:
        return ResponseUtil.failure(msg="单次最多删除 500 个会话")
    deleted = await XhlAiChatLogService.delete_sessions_batch_services(query_db, ids)
    return ResponseUtil.success(data={"deleted": deleted}, msg=f"成功删除 {deleted} 个会话")


@xhl_ai_chat_log_controller.get(
    '/overview',
    summary='AI 对话总览统计',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:chat:overview')],
)
async def get_ai_chat_overview(
    request: Request,
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    stats = await XhlAiChatLogService.get_overview_services(query_db)
    return ResponseUtil.success(data=stats)
