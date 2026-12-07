"""
馨乐惠 用户标签 — Service 层
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.dao.xhl_user_tag_dao import XhlUserTagDao, XhlUserTagRelDao
from utils.log_util import logger


class XhlUserTagService:
    """标签服务"""

    @staticmethod
    async def list_tags_services(
        query_db: AsyncSession,
        category: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        tags = await XhlUserTagDao.list_tags(query_db, category=category)
        return [_format_tag(t) for t in tags]

    @staticmethod
    async def create_tag_services(
        query_db: AsyncSession,
        tag_data: dict[str, Any],
    ) -> dict[str, Any]:
        # 检查重名
        existing = await XhlUserTagDao.list_tags(query_db)
        for t in existing:
            if t.name == tag_data.get("name"):
                raise HTTPException(status_code=400, detail={"code": "TAG_EXISTS", "message": "标签名已存在"})

        tag = await XhlUserTagDao.create(query_db, **tag_data)
        logger.info(f"[xhl] 新增标签: {tag.name}")
        return _format_tag(tag)

    @staticmethod
    async def update_tag_services(
        query_db: AsyncSession,
        tag_id: int,
        tag_data: dict[str, Any],
    ) -> dict[str, Any] | None:
        tag = await XhlUserTagDao.update(query_db, tag_id, **tag_data)
        if not tag:
            return None
        return _format_tag(tag)

    @staticmethod
    async def delete_tag_services(query_db: AsyncSession, tag_id: int) -> bool:
        return await XhlUserTagDao.delete(query_db, tag_id)

    @staticmethod
    async def get_stats_services(query_db: AsyncSession) -> list[dict[str, Any]]:
        return await XhlUserTagRelDao.get_stats(query_db)

    @staticmethod
    async def get_users_by_tag_services(
        query_db: AsyncSession,
        tag_id: int,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        return await XhlUserTagRelDao.get_users_by_tag(query_db, tag_id, limit=limit)

    @staticmethod
    async def tag_user_services(
        query_db: AsyncSession,
        user_id: str,
        tag_id: int,
        source: str = "manual",
    ) -> dict[str, Any]:
        ok = await XhlUserTagRelDao.add_user_tag(query_db, user_id, tag_id, source=source)
        return {"added": ok, "userId": user_id, "tagId": tag_id}

    @staticmethod
    async def untag_user_services(
        query_db: AsyncSession,
        user_id: str,
        tag_id: int,
    ) -> dict[str, Any]:
        ok = await XhlUserTagRelDao.remove_user_tag(query_db, user_id, tag_id)
        return {"removed": ok, "userId": user_id, "tagId": tag_id}

    @staticmethod
    async def get_user_tags_services(
        query_db: AsyncSession,
        user_id: str,
    ) -> list[dict[str, Any]]:
        return await XhlUserTagRelDao.get_user_tags(query_db, user_id)

    @staticmethod
    async def auto_tag_services(
        query_db: AsyncSession,
        user_id: str,
        keywords: list[str],
    ) -> dict[str, Any]:
        """
        AI 自动打标（基于关键词匹配）

        实际生产应该用 LLM 分类，这里用关键词匹配做 demo。
        """
        all_tags = await XhlUserTagDao.list_tags(query_db)
        text = " ".join(keywords).lower()
        matched = []
        for tag in all_tags:
            if tag.name in text:
                await XhlUserTagRelDao.add_user_tag(query_db, user_id, tag.id, source="ai", confidence=0.85)
                matched.append(tag.name)
        return {"userId": user_id, "tagged": matched, "count": len(matched)}


def _format_tag(t) -> dict[str, Any]:
    return {
        "id": t.id,
        "name": t.name,
        "color": t.color,
        "category": t.category or "user",
        "description": t.description or "",
        "isSystem": t.is_system,
        "createdAt": t.created_at.isoformat() if t.created_at else None,
    }
