"""
馨乐惠 用户长期记忆 — DAO
"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.entity.do.xhl_user_memory_do import XhlUserMemory


class XhlUserMemoryDao:
    """记忆数据访问"""

    @staticmethod
    async def get_by_user(
        query_db: AsyncSession,
        user_id: str,
        category: Optional[str] = None,
        only_active: bool = True,
    ) -> list[XhlUserMemory]:
        """查某用户的所有记忆"""
        where = [XhlUserMemory.user_id == user_id]
        if category:
            where.append(XhlUserMemory.category == category)
        if only_active:
            where.append(XhlUserMemory.is_active == 1)
        stmt = select(XhlUserMemory).where(and_(*where)).order_by(XhlUserMemory.category, XhlUserMemory.id)
        result = await query_db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_by_id(query_db: AsyncSession, memory_id: int) -> XhlUserMemory | None:
        stmt = select(XhlUserMemory).where(XhlUserMemory.id == memory_id)
        return (await query_db.execute(stmt)).scalar_one_or_none()

    @staticmethod
    async def get_by_user_key(
        query_db: AsyncSession,
        user_id: str,
        memory_key: str,
    ) -> XhlUserMemory | None:
        stmt = select(XhlUserMemory).where(
            and_(XhlUserMemory.user_id == user_id, XhlUserMemory.memory_key == memory_key)
        )
        return (await query_db.execute(stmt)).scalar_one_or_none()

    @staticmethod
    async def create(query_db: AsyncSession, **kwargs) -> XhlUserMemory:
        mem = XhlUserMemory(**kwargs)
        query_db.add(mem)
        await query_db.commit()
        await query_db.refresh(mem)
        return mem

    @staticmethod
    async def update(query_db: AsyncSession, memory_id: int, **kwargs) -> XhlUserMemory | None:
        mem = await XhlUserMemoryDao.get_by_id(query_db, memory_id)
        if not mem:
            return None
        for k, v in kwargs.items():
            if v is not None and hasattr(mem, k):
                setattr(mem, k, v)
        await query_db.commit()
        await query_db.refresh(mem)
        return mem

    @staticmethod
    async def upsert(
        query_db: AsyncSession,
        user_id: str,
        memory_key: str,
        memory_value: str,
        category: str = "profile",
        source: str = "manual",
        confidence: float = 1.0,
    ) -> tuple[XhlUserMemory, bool]:
        """插入或更新（按 user_id+memory_key 唯一）"""
        existing = await XhlUserMemoryDao.get_by_user_key(query_db, user_id, memory_key)
        if existing:
            existing.memory_value = memory_value
            existing.category = category or existing.category
            existing.source = source or existing.source
            existing.confidence = confidence or existing.confidence
            existing.is_active = 1
            await query_db.commit()
            await query_db.refresh(existing)
            return existing, False
        mem = await XhlUserMemoryDao.create(
            query_db,
            user_id=user_id,
            memory_key=memory_key,
            memory_value=memory_value,
            category=category,
            source=source,
            confidence=confidence,
            is_active=1,
        )
        return mem, True

    @staticmethod
    async def delete(query_db: AsyncSession, memory_id: int) -> bool:
        mem = await XhlUserMemoryDao.get_by_id(query_db, memory_id)
        if not mem:
            return False
        await query_db.delete(mem)
        await query_db.commit()
        return True

    @staticmethod
    async def count_by_user(query_db: AsyncSession, user_id: str) -> int:
        stmt = select(func.count()).select_from(XhlUserMemory).where(
            and_(XhlUserMemory.user_id == user_id, XhlUserMemory.is_active == 1)
        )
        return (await query_db.execute(stmt)).scalar() or 0
