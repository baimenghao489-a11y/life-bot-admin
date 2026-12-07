"""
馨乐惠 商品知识库 — Controller

端点：
- GET    /xhl/ai/product/page              分页查询（直连 PG）
- GET    /xhl/ai/product/{sku_id}          详情
- POST   /xhl/ai/product                   新增
- PUT    /xhl/ai/product                   编辑
- DELETE /xhl/ai/product                   批量删除
- PUT    /xhl/ai/product/{sku_id}/status   上下架
- POST   /xhl/ai/product/sync-vector       触发向量同步（PG no-op）

数据源：PG（我们后端），CRUD 直接改 PG
"""
from typing import Annotated

from fastapi import Body, Path, Query, Request, Response

from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import PreAuthDependency
from common.router import APIRouterPro
from common.vo import PageResponseModel
from module_xhl_ai_ops.service.xhl_product_service import XhlProductService
from utils.response_util import ResponseUtil


xhl_product_controller = APIRouterPro(
    prefix='/xhl/ai/product',
    order_num=22,
    tags=['XHL-商品知识库'],
    dependencies=[PreAuthDependency()],
)


@xhl_product_controller.get(
    '/page',
    summary='商品分页列表（PG 数据源）',
    response_model=PageResponseModel,
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:list')],
)
async def get_product_page(
    request: Request,
    # 同时支持 pageNum/pageSize(前端)和 page_num/page_size(规范)两种命名
    page_num: int = Query(default=1, ge=1, alias='pageNum'),
    page_size: int = Query(default=20, ge=1, le=200, alias='pageSize'),
    sku_id: str | None = Query(default=None, alias='skuId'),
    name: str | None = Query(default=None),
    category: str | None = Query(default=None),
    status: int | None = Query(default=None, ge=0, le=1),
    keyword: str | None = Query(default=None),
) -> Response:
    # PageResponseModel 需要 pageNum/pageSize/total/hasNext/rows 全部字段
    result = await XhlProductService.get_page_services({
        "page_num": page_num,
        "page_size": page_size,
        "sku_id": sku_id,
        "name": name,
        "category": category,
        "status": status,
        "keyword": keyword,
    })
    return ResponseUtil.success(data=result)


@xhl_product_controller.get(
    '/{sku_id}',
    summary='商品详情（PG 数据源）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:list')],
)
async def get_product_detail(
    request: Request,
    sku_id: Annotated[str, Path(description='商品 SKU')],
) -> Response:
    detail = await XhlProductService.get_detail_services(sku_id)
    if not detail:
        return ResponseUtil.failure(msg="商品不存在")
    return ResponseUtil.success(data=detail)


@xhl_product_controller.post(
    '',
    summary='新增商品（写入 PG）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:add')],
)
async def create_product(
    request: Request,
    product: dict = Body(...),
) -> Response:
    try:
        result = await XhlProductService.create_services(product)
        return ResponseUtil.success(data=result, msg="新增成功")
    except Exception as e:
        detail = e.detail if hasattr(e, 'detail') else str(e)
        return ResponseUtil.failure(msg=str(detail))


@xhl_product_controller.put(
    '',
    summary='编辑商品（写 PG）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:edit')],
)
async def update_product(
    request: Request,
    product: dict = Body(...),
) -> Response:
    # 兼容前端可能传 skuId 或 id
    sku_id = product.pop("id", None) or product.get("skuId") or product.get("product_id")
    if not sku_id:
        return ResponseUtil.failure(msg="缺少 skuId")
    result = await XhlProductService.update_services(sku_id, product)
    if not result:
        return ResponseUtil.failure(msg="商品不存在")
    return ResponseUtil.success(data=result, msg="编辑成功")


@xhl_product_controller.delete(
    '',
    summary='批量删除商品（删 PG）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:remove')],
)
async def delete_products(
    request: Request,
    product_ids: Annotated[list[str], Body(embed=True, alias='productIds')],
) -> Response:
    n = await XhlProductService.delete_services(product_ids)
    return ResponseUtil.success(msg=f"删除 {n} 个商品")


@xhl_product_controller.put(
    '/{sku_id}/status',
    summary='上下架（PG status 字段）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:edit')],
)
async def toggle_product_status(
    request: Request,
    sku_id: Annotated[str, Path()],
    status: Annotated[int, Body(embed=True, ge=0, le=1)],
) -> Response:
    ok = await XhlProductService.update_status_services(sku_id, status)
    if not ok:
        return ResponseUtil.failure(msg="商品不存在")
    return ResponseUtil.success(msg="已更新状态")


@xhl_product_controller.post(
    '/sync-vector',
    summary='触发向量同步（PG no-op）',
    dependencies=[UserInterfaceAuthDependency('xhl:ai:product:sync')],
)
async def sync_vector(
    request: Request,
    body: dict = Body(default_factory=dict),
) -> Response:
    product_ids = body.get("productIds", []) if isinstance(body, dict) else []
    result = await XhlProductService.sync_vector_services(product_ids)
    return ResponseUtil.success(data=result)
