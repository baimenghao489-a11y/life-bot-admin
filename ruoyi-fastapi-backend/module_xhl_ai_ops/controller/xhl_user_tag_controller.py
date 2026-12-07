"""
馨乐惠 用户标签 — Controller

端点：
- GET    /xhl/user-tag/list                 标签列表
- GET    /xhl/user-tag/{id}                 标签详情
- POST   /xhl/user-tag                      新增标签
- PUT    /xhl/user-tag/{id}                 编辑
- DELETE /xhl/user-tag/{id}                 删除
- GET    /xhl/user-tag/stats                分布统计
- GET    /xhl/user-tag/{id}/users           该标签的用户列表
- POST   /xhl/user-tag/tag-user             给用户打标
- POST   /xhl/user-tag/untag-user           取消打标
- GET    /xhl/user-tag/user/{user_id}       某用户的所有标签
- POST   /xhl/user-tag/auto-tag             AI 自动打标
"""
from typing import Annotated

from fastapi import Body, Path, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from module_xhl_ai_ops.service.xhl_user_tag_service import XhlUserTagService
from utils.response_util import ResponseUtil


xhl_user_tag_controller = APIRouterPro(
    prefix='/xhl/user-tag',
    order_num=23,
    tags=['XHL-用户标签'],
    dependencies=[PreAuthDependency()],
)


@xhl_user_tag_controller.get(
    '/list',
    summary='标签列表',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:list')],
)
async def list_tags(
    request: Request,
    category: str | None = Query(default=None),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    tags = await XhlUserTagService.list_tags_services(query_db, category=category)
    return ResponseUtil.success(data=tags)


@xhl_user_tag_controller.get(
    '/stats',
    summary='标签分布统计',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:list')],
)
async def get_tag_stats(
    request: Request,
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    stats = await XhlUserTagService.get_stats_services(query_db)
    return ResponseUtil.success(data=stats)


@xhl_user_tag_controller.get(
    '/{tag_id}/users',
    summary='某标签下的用户',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:list')],
)
async def get_users_by_tag(
    request: Request,
    tag_id: Annotated[int, Path()],
    limit: int = Query(default=100, ge=1, le=500),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    users = await XhlUserTagService.get_users_by_tag_services(query_db, tag_id, limit=limit)
    return ResponseUtil.success(data=users)


@xhl_user_tag_controller.post(
    '/tag-user',
    summary='给用户打标',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:edit')],
)
async def tag_user(
    request: Request,
    payload: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserTagService.tag_user_services(
        query_db, payload.get("userId", ""), payload.get("tagId", 0), source=payload.get("source", "manual")
    )
    return ResponseUtil.success(data=result)


@xhl_user_tag_controller.post(
    '/untag-user',
    summary='取消打标',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:remove')],
)
async def untag_user(
    request: Request,
    payload: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserTagService.untag_user_services(
        query_db, payload.get("userId", ""), payload.get("tagId", 0)
    )
    return ResponseUtil.success(data=result)


@xhl_user_tag_controller.get(
    '/user/{user_id}',
    summary='某用户的所有标签',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:list')],
)
async def get_user_tags(
    request: Request,
    user_id: Annotated[str, Path()],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    tags = await XhlUserTagService.get_user_tags_services(query_db, user_id)
    return ResponseUtil.success(data=tags)


@xhl_user_tag_controller.post(
    '/auto-tag',
    summary='AI 自动打标',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:autoTag')],
)
async def auto_tag(
    request: Request,
    payload: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserTagService.auto_tag_services(
        query_db, payload.get("userId", ""), payload.get("keywords", [])
    )
    return ResponseUtil.success(data=result)


@xhl_user_tag_controller.post(
    '',
    summary='新增标签',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:add')],
)
async def create_tag(
    request: Request,
    tag: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    try:
        result = await XhlUserTagService.create_tag_services(query_db, tag)
        return ResponseUtil.success(data=result, msg="新增成功")
    except Exception as e:
        return ResponseUtil.failure(msg=str(e.detail if hasattr(e, 'detail') else e))


@xhl_user_tag_controller.put(
    '/{tag_id}',
    summary='编辑标签',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:edit')],
)
async def update_tag(
    request: Request,
    tag_id: Annotated[int, Path()],
    tag: dict = Body(...),
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    result = await XhlUserTagService.update_tag_services(query_db, tag_id, tag)
    if not result:
        return ResponseUtil.failure(msg="标签不存在")
    return ResponseUtil.success(data=result, msg="编辑成功")


@xhl_user_tag_controller.delete(
    '/{tag_id}',
    summary='删除标签',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:userTag:remove')],
)
async def delete_tag(
    request: Request,
    tag_id: Annotated[int, Path()],
    query_db: AsyncSession = DBSessionDependency(),
) -> Response:
    ok = await XhlUserTagService.delete_tag_services(query_db, tag_id)
    if not ok:
        return ResponseUtil.failure(msg="标签不存在")
    return ResponseUtil.success(msg="删除成功")
