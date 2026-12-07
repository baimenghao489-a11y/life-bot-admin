"""
馨乐惠 商品库 — PostgreSQL 独立引擎（直连我们后端的 PG 库）

RuoYi 主库仍是 MySQL（sys_user/menu/role 等系统表），
商品数据来自我们后端的 PostgreSQL（避免双写/同步问题）。
"""
from __future__ import annotations

import os
from urllib.parse import quote_plus

import asyncpg


class XhlPgPool:
    """PG 连接池单例"""

    _pool: asyncpg.Pool | None = None

    @classmethod
    async def get_pool(cls) -> asyncpg.Pool:
        if cls._pool is None:
            cls._pool = await asyncpg.create_pool(
                host=os.getenv("XHL_PG_HOST", "host.docker.internal"),
                port=int(os.getenv("XHL_PG_PORT", "5432")),
                user=os.getenv("XHL_PG_USER", "xhl_user"),
                password=os.getenv("XHL_PG_PASSWORD", "xhl_pass_2026"),
                database=os.getenv("XHL_PG_DB", "xhl_ai"),
                min_size=2,
                max_size=10,
                command_timeout=10,
            )
        return cls._pool

    @classmethod
    async def close(cls) -> None:
        if cls._pool is not None:
            await cls._pool.close()
            cls._pool = None


# 商品字段映射
# 我们后端 PG 的 products 表字段 → RuoYi 商品 VO
PG_PRODUCT_COLUMNS = """
    product_id    AS "skuId",
    title         AS "name",
    brand         AS "brand",
    category      AS "category",
    sub_category  AS "subCategory",
    base_price    AS "price",
    image_path    AS "imageUrl",
    marketing_description AS "description",
    tags          AS "tags",
    COALESCE(array_length(embedding, 1), 0) AS "embeddingDim"
"""
