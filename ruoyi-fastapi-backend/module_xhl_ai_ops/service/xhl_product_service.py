"""
馨乐惠 商品知识库 — Service 层（PG 数据源）
"""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from module_xhl_ai_ops.dao.xhl_product_dao import XhlProductDao
from utils.log_util import logger


class XhlProductService:
    """商品服务（PG 数据源）"""

    @staticmethod
    async def get_page_services(page_query: dict[str, Any]) -> dict[str, Any]:
        page_num = page_query.get("page_num", 1)
        page_size = page_query.get("page_size", 20)
        products, total = await XhlProductDao.get_page(
            page_num=page_num,
            page_size=page_size,
            sku_id=page_query.get("sku_id"),
            name=page_query.get("name"),
            category=page_query.get("category"),
            status=page_query.get("status"),
            keyword=page_query.get("keyword"),
        )
        # PageResponseModel 需要 pageNum/pageSize/total/hasNext/rows 全部字段
        # 否则前端 element-plus pager 算总页数会异常
        return {
            "rows": [_add_id_and_meta(p, idx) for idx, p in enumerate(products)],
            "total": total,
            "pageNum": page_num,
            "pageSize": page_size,
            "hasNext": (page_num * page_size) < total,
        }

    @staticmethod
    async def get_detail_services(sku_id: str) -> dict[str, Any] | None:
        prod = await XhlProductDao.get_by_sku(sku_id)
        if not prod:
            return None
        return _add_id_and_meta(prod, 0)

    @staticmethod
    async def create_services(product_data: dict[str, Any]) -> dict[str, Any]:
        """新增商品到 PG"""
        sku_id = product_data.get("skuId") or product_data.get("product_id", "")
        if not sku_id:
            raise HTTPException(status_code=400, detail={"code": "SKU_MISSING", "message": "SKU 必填"})

        if await XhlProductDao.sku_exists(sku_id):
            raise HTTPException(status_code=400, detail={"code": "SKU_EXISTS", "message": "SKU 已存在"})

        prod = await XhlProductDao.create(product_data)
        if not prod:
            raise HTTPException(status_code=500, detail={"code": "DB_ERROR", "message": "写入失败"})
        logger.info(f"[xhl] 新增商品: {sku_id} - {prod.get('name', '')}")
        return _add_id_and_meta(prod, 0)

    @staticmethod
    async def update_services(sku_id: str, product_data: dict[str, Any]) -> dict[str, Any] | None:
        """编辑商品"""
        # SKU 修改时检查唯一
        if "skuId" in product_data and product_data["skuId"] != sku_id:
            existing = await XhlProductDao.get_by_sku(product_data["skuId"])
            if existing:
                raise HTTPException(status_code=400, detail={"code": "SKU_EXISTS", "message": "SKU 已存在"})

        prod = await XhlProductDao.update(sku_id, product_data)
        if not prod:
            return None
        logger.info(f"[xhl] 编辑商品: {sku_id}")
        return _add_id_and_meta(prod, 0)

    @staticmethod
    async def delete_services(sku_ids: list[str]) -> int:
        """批量删除"""
        n = await XhlProductDao.delete(sku_ids)
        logger.info(f"[xhl] 删除商品: {n} 个")
        return n

    @staticmethod
    async def update_status_services(sku_id: str, status: int) -> bool:
        """上下架"""
        ok = await XhlProductDao.update_status(sku_id, status)
        if ok:
            logger.info(f"[xhl] 上下架: {sku_id} -> {status}")
        return ok

    @staticmethod
    async def sync_vector_services(product_ids: list) -> dict[str, Any]:
        """触发向量同步（PG no-op）"""
        return {
            "submitted": len(product_ids),
            "message": f"PG 商品数据已同步完成，无需重复处理（{len(product_ids)} 个）",
        }


def _add_id_and_meta(p: dict, idx: int) -> dict[str, Any]:
    return {
        **p,
        "id": idx + 1,
        "viewCount": 0,
        "recommendCount": 0,
        "vectorSyncedAt": None,
    }
