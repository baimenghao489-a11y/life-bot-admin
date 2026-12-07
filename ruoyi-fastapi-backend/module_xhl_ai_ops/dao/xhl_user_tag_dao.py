"""
馨乐惠 用户标签 — DAO
"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.entity.do.xhl_user_tag_do import XhlUserTag, XhlUserTagRel


class XhlUserTagDao:
    """标签定义 DAO"""

    @staticmethod
    async def list_tags(
        query_db: AsyncSession,
        category: Optional[str] = None,
    ) -> list[XhlUserTag]:
        where = []
        if category:
            where.append(XhlUserTag.category == category)
        stmt = select(XhlUserTag)
        if where:
            stmt = stmt.where(and_(*where))
        stmt = stmt.order_by(XhlUserTag.category, XhlUserTag.id)
        result = await query_db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_by_id(query_db: AsyncSession, tag_id: int) -> XhlUserTag | None:
        stmt = select(XhlUserTag).where(XhlUserTag.id == tag_id)
        return (await query_db.execute(stmt)).scalar_one_or_none()

    @staticmethod
    async def create(query_db: AsyncSession, **kwargs) -> XhlUserTag:
        tag = XhlUserTag(**kwargs)
        query_db.add(tag)
        await query_db.commit()
        await query_db.refresh(tag)
        return tag

    @staticmethod
    async def update(query_db: AsyncSession, tag_id: int, **kwargs) -> XhlUserTag | None:
        tag = await XhlUserTagDao.get_by_id(query_db, tag_id)
        if not tag:
            return None
        for k, v in kwargs.items():
            if v is not None and hasattr(tag, k):
                setattr(tag, k, v)
        await query_db.commit()
        await query_db.refresh(tag)
        return tag

    @staticmethod
    async def delete(query_db: AsyncSession, tag_id: int) -> bool:
        tag = await XhlUserTagDao.get_by_id(query_db, tag_id)
        if not tag:
            return False
        # 先删关联
        rels = (await query_db.execute(
            select(XhlUserTagRel).where(XhlUserTagRel.tag_id == tag_id)
        )).scalars().all()
        for r in rels:
            await query_db.delete(r)
        await query_db.delete(tag)
        await query_db.commit()
        return True


class XhlUserTagRelDao:
    """标签关联 DAO"""

    @staticmethod
    async def get_stats(query_db: AsyncSession) -> list[dict[str, Any]]:
        """标签分布统计"""
        stmt = (
            select(
                XhlUserTag.id.label('tag_id'),
                XhlUserTag.name.label('tag_name'),
                XhlUserTag.color,
                XhlUserTag.category,
                func.count(XhlUserTagRel.id).label('user_count'),
            )
            .outerjoin(XhlUserTagRel, XhlUserTagRel.tag_id == XhlUserTag.id)
            .group_by(XhlUserTag.id, XhlUserTag.name, XhlUserTag.color, XhlUserTag.category)
            .order_by(desc('user_count'))
        )
        rows = (await query_db.execute(stmt)).all()
        return [
            {
                "tagId": r.tag_id,
                "tagName": r.tag_name,
                "color": r.color,
                "category": r.category,
                "userCount": int(r.user_count),
            }
            for r in rows
        ]

    @staticmethod
    async def get_users_by_tag(
        query_db: AsyncSession,
        tag_id: int,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """某标签下的用户"""
        stmt = (
            select(XhlUserTagRel)
            .where(XhlUserTagRel.tag_id == tag_id)
            .order_by(desc(XhlUserTagRel.created_at))
            .limit(limit)
        )
        rows = (await query_db.execute(stmt)).scalars().all()
        return [
            {
                "userId": r.user_id,
                "source": r.source,
                "confidence": float(r.confidence),
                "taggedAt": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]

    @staticmethod
    async def add_user_tag(
        query_db: AsyncSession,
        user_id: str,
        tag_id: int,
        source: str = "manual",
        confidence: float = 1.0,
    ) -> bool:
        """给用户打标（已存在则跳过）"""
        from datetime import datetime
        existing = (await query_db.execute(
            select(XhlUserTagRel).where(
                and_(XhlUserTagRel.user_id == user_id, XhlUserTagRel.tag_id == tag_id)
            )
        )).scalar_one_or_none()
        if existing:
            return False  # 已存在
        rel = XhlUserTagRel(
            user_id=user_id,
            tag_id=tag_id,
            source=source,
            confidence=confidence,
        )
        query_db.add(rel)
        await query_db.commit()
        return True

    @staticmethod
    async def remove_user_tag(
        query_db: AsyncSession,
        user_id: str,
        tag_id: int,
    ) -> bool:
        rel = (await query_db.execute(
            select(XhlUserTagRel).where(
                and_(XhlUserTagRel.user_id == user_id, XhlUserTagRel.tag_id == tag_id)
            )
        )).scalar_one_or_none()
        if not rel:
            return False
        await query_db.delete(rel)
        await query_db.commit()
        return True

    @staticmethod
    async def get_user_tags(
        query_db: AsyncSession,
        user_id: str,
    ) -> list[dict[str, Any]]:
        """某用户的所有标签"""
        stmt = (
            select(XhlUserTag, XhlUserTagRel)
            .join(XhlUserTagRel, XhlUserTagRel.tag_id == XhlUserTag.id)
            .where(XhlUserTagRel.user_id == user_id)
        )
        rows = (await query_db.execute(stmt)).all()
        return [
            {
                "tagId": tag.id,
                "tagName": tag.name,
                "color": tag.color,
                "category": tag.category,
                "source": rel.source,
                "confidence": float(rel.confidence),
                "taggedAt": rel.created_at.isoformat() if rel.created_at else None,
            }
            for tag, rel in rows
        ]
