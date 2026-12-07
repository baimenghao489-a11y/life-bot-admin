"""
馨乐惠 用户长期记忆 — Controller

端点：
- GET    /xhl/user-memory/list?userId=...     查某用户的所有记忆
- GET    /xhl/user-memory/{id}                 查单条
- POST   /xhl/user-memory                      新增
- PUT    /xhl/user-memory/{id}                 编辑
- DELETE /xhl/user-memory/{id}                 删除
- POST   /xhl/user-memory/extract              从对话提取记忆
- GET    /xhl/user-memory/keys                 白名单 key 列表
"""
from typing import Annotated

from fastapi import Body, Path, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from module_xhl_ai_ops.service.xhl_user_memory_service import ALLOWED_MEMORY_KEYS, XhlUserMemoryService
from utils.response_util import ResponseUtil


xhl_user_memory_controller = APIRouterPro(
    prefix='/xhl/user-memory',
    order_num=24,
    tags=['XHL-用户记忆'],
    dependencies=[PreAuthDependency()],
)


@xhl_user_memory_controller.get(
    '/list',
    summary='查某用户的所有记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:list')],
)
async def list_user_memories(
    request: Request,
    user_id: Annotated[str, Query(description='用户ID')],
    category: str | None = Query(default=None),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    mems = await XhlUserMemoryService.get_user_memories_services(query_db, user_id, category=category)
    return ResponseUtil.success(data=mems)


@xhl_user_memory_controller.get(
    '/keys',
    summary='白名单 memory_key 列表',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:list')],
)
async def get_allowed_keys(
    request: Request,
) -> Response:
    return ResponseUtil.success(data=sorted(ALLOWED_MEMORY_KEYS))


@xhl_user_memory_controller.get(
    '/{memory_id}',
    summary='查单条记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:list')],
)
async def get_memory_detail(
    request: Request,
    memory_id: Annotated[int, Path()],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    detail = await XhlUserMemoryService.get_memory_detail_services(query_db, memory_id)
    if not detail:
        return ResponseUtil.failure(msg="记忆不存在")
    return ResponseUtil.success(data=detail)


@xhl_user_memory_controller.post(
    '',
    summary='新增记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:add')],
)
async def create_memory(
    request: Request,
    memory: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    try:
        result = await XhlUserMemoryService.create_memory_services(query_db, memory)
        return ResponseUtil.success(data=result, msg="新增成功")
    except Exception as e:
        return ResponseUtil.failure(msg=str(e.detail if hasattr(e, 'detail') else e))


@xhl_user_memory_controller.put(
    '/{memory_id}',
    summary='编辑记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:edit')],
)
async def update_memory(
    request: Request,
    memory_id: Annotated[int, Path()],
    memory: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserMemoryService.update_memory_services(query_db, memory_id, memory)
    if not result:
        return ResponseUtil.failure(msg="记忆不存在")
    return ResponseUtil.success(data=result, msg="编辑成功")


@xhl_user_memory_controller.delete(
    '/{memory_id}',
    summary='删除记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:remove')],
)
async def delete_memory(
    request: Request,
    memory_id: Annotated[int, Path()],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    ok = await XhlUserMemoryService.delete_memory_services(query_db, memory_id)
    if not ok:
        return ResponseUtil.failure(msg="记忆不存在")
    return ResponseUtil.success(msg="删除成功")


@xhl_user_memory_controller.post(
    '/extract',
    summary='从对话提取记忆',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:memory:add')],
)
async def extract_memories(
    request: Request,
    payload: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserMemoryService.extract_from_conversation_services(
        query_db, payload.get("userId", ""), payload.get("messages", [])
    )
    return ResponseUtil.success(data=result)
