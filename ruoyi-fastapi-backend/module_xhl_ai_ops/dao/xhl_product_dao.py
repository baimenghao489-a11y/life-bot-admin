"""
馨乐惠 商品知识库 — DAO

数据源：我们后端的 PostgreSQL（xhl_ai.products 表）
RuoYi admin 的 CRUD 直接改 PG。
"""
from __future__ import annotations

from typing import Any

import asyncpg

from module_xhl_ai_ops.engine.xhl_pg_engine import XhlPgPool


# PG products 表的字段列表
_PG_SELECT = (
    "product_id, title, brand, category, sub_category, base_price, "
    "image_path, marketing_description, tags, status"
)


def _format_pg_row(row: Any) -> dict[str, Any]:
    """PG 行 → RuoYi 商品 VO 格式"""
    r = row._mapping if hasattr(row, "_mapping") else row

    tags_raw = r.get("tags") or []
    if isinstance(tags_raw, list):
        tags_str = ",".join(str(t) for t in tags_raw)
    else:
        tags_str = str(tags_raw)

    return {
        "skuId": r.get("product_id", ""),
        "name": r.get("title", ""),
        "brand": r.get("brand", "") or "",
        "category": r.get("category", "") or "",
        "subCategory": r.get("sub_category", "") or "",
        "price": float(r.get("base_price") or 0),
        "originalPrice": float(r.get("base_price") or 0),
        "imageUrl": r.get("image_path", "") or "",
        "description": r.get("marketing_description", "") or "",
        "tags": tags_str,
        "targetAudience": "",
        "status": int(r.get("status", 1) or 1),
        "isFeatured": 0,
        "vectorSyncStatus": 2,
    }


class XhlProductDao:
    """商品 DAO（直连 PG）"""

    @staticmethod
    async def get_page(
        page_num: int = 1,
        page_size: int = 20,
        sku_id: str | None = None,
        name: str | None = None,
        category: str | None = None,
        status: int | None = None,
        keyword: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """分页查商品"""
        pool = await XhlPgPool.get_pool()

        wheres: list[str] = []
        params: list[Any] = []
        idx = 1
        if sku_id:
            wheres.append(f"product_id ILIKE ${idx}")
            params.append(f"%{sku_id}%")
            idx += 1
        if name:
            wheres.append(f"title ILIKE ${idx}")
            params.append(f"%{name}%")
            idx += 1
        if category:
            wheres.append(f"category = ${idx}")
            params.append(category)
            idx += 1
        if status is not None:
            wheres.append(f"status = ${idx}")
            params.append(status)
            idx += 1
        if keyword:
            wheres.append(f"(title ILIKE ${idx} OR marketing_description ILIKE ${idx})")
            params.append(f"%{keyword}%")
            idx += 1

        where_clause = ("WHERE " + " AND ".join(wheres)) if wheres else ""
        offset = (page_num - 1) * page_size

        async with pool.acquire() as conn:
            total = await conn.fetchval(
                f"SELECT COUNT(*) FROM products {where_clause}", *params
            ) or 0
            rows = await conn.fetch(
                f"SELECT {_PG_SELECT} FROM products {where_clause} "
                f"ORDER BY product_id LIMIT {page_size} OFFSET {offset}",
                *params,
            )

        return [_format_pg_row(r) for r in rows], int(total)

    @staticmethod
    async def get_by_sku(sku_id: str) -> dict[str, Any] | None:
        pool = await XhlPgPool.get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                f"SELECT {_PG_SELECT} FROM products WHERE product_id = $1",
                sku_id,
            )
        return _format_pg_row(row) if row else None

    @staticmethod
    async def sku_exists(sku_id: str) -> bool:
        pool = await XhlPgPool.get_pool()
        async with pool.acquire() as conn:
            return bool(await conn.fetchval(
                "SELECT 1 FROM products WHERE product_id = $1", sku_id
            ))

    @staticmethod
    async def create(data: dict[str, Any]) -> dict[str, Any] | None:
        """新增商品到 PG"""
        pool = await XhlPgPool.get_pool()
        tags = data.get("tags", "")
        if isinstance(tags, str):
            tags_list = [t.strip() for t in tags.split(",") if t.strip()]
        elif isinstance(tags, list):
            tags_list = tags
        else:
            tags_list = []

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO products (
                    product_id, title, brand, category, sub_category, base_price,
                    image_path, marketing_description, tags, status,
                    suitable_for_elderly
                ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9::jsonb,$10,$11)
                RETURNING product_id, title, brand, category, sub_category,
                          base_price, image_path, marketing_description,
                          tags, status
                """,
                data.get("skuId") or data.get("product_id"),
                data.get("name") or data.get("title", ""),
                data.get("brand", "馨乐惠"),
                data.get("category", ""),
                data.get("subCategory", ""),
                float(data.get("price") or data.get("base_price") or 0),
                data.get("imageUrl", ""),
                data.get("description", ""),
                __import__("json").dumps(tags_list, ensure_ascii=False),
                int(data.get("status", 1)),
                bool(data.get("suitableForElderly", False)),
            )
        return _format_pg_row(row) if row else None

    @staticmethod
    async def update(sku_id: str, data: dict[str, Any]) -> dict[str, Any] | None:
        """更新商品"""
        pool = await XhlPgPool.get_pool()

        # 构造 SET 子句
        sets: list[str] = []
        params: list[Any] = []
        idx = 1
        field_map = {
            "name": "title",
            "skuId": "product_id",
            "imageUrl": "image_path",
            "description": "marketing_description",
            "subCategory": "sub_category",
            "price": "base_price",
        }
        for k, v in data.items():
            if v is None:
                continue
            col = field_map.get(k, k)
            if col == "product_id":
                # 业务上禁止改主键
                continue
            if col == "tags":
                if isinstance(v, str):
                    v = [t.strip() for t in v.split(",") if t.strip()]
                v = __import__("json").dumps(v, ensure_ascii=False)
                sets.append(f"{col} = ${idx}::jsonb")
            elif col in ("base_price", "price"):
                sets.append(f"{col} = ${idx}")
            elif col == "status":
                sets.append(f"{col} = ${idx}")
            else:
                sets.append(f"{col} = ${idx}")
            params.append(v)
            idx += 1

        if not sets:
            return await XhlProductDao.get_by_sku(sku_id)

        params.append(sku_id)
        sql = f"""
            UPDATE products SET {', '.join(sets)}
            WHERE product_id = ${idx}
            RETURNING product_id, title, brand, category, sub_category,
                      base_price, image_path, marketing_description,
                      tags, status
        """
        async with pool.acquire() as conn:
            row = await conn.fetchrow(sql, *params)
        return _format_pg_row(row) if row else None

    @staticmethod
    async def delete(sku_ids: list[str]) -> int:
        """批量删除"""
        if not sku_ids:
            return 0
        pool = await XhlPgPool.get_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM products WHERE product_id = ANY($1::text[])",
                sku_ids,
            )
        # result 形如 "DELETE 3"
        try:
            return int(result.split()[-1])
        except Exception:
            return 0

    @staticmethod
    async def update_status(sku_id: str, status: int) -> bool:
        """上下架"""
        pool = await XhlPgPool.get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "UPDATE products SET status = $1 WHERE product_id = $2 RETURNING product_id",
                status, sku_id,
            )
        return row is not None

    @staticmethod
    async def set_sync_status(product_ids: list, status: int) -> int:
        """PG no-op"""
        return len(product_ids)
