"""
馨乐惠 用户长期记忆 — Service 层
"""
from __future__ import annotations

import json
import re
from typing import Any, Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.dao.xhl_user_memory_dao import XhlUserMemoryDao
from utils.log_util import logger


# 预设的"记忆键"白名单（防止任意 key 污染）
ALLOWED_MEMORY_KEYS = {
    # profile - 基础档案
    "nickname", "real_name", "age", "gender", "city", "occupation",
    # health - 健康
    "health_conditions", "allergies", "medications", "dietary_restrictions", "mobility",
    # preference - 偏好
    "preferred_brands", "price_range", "shopping_style", "language",
    # relationship - 关系
    "family_members", "emergency_contact", "caregiver",
    # history - 历史
    "previous_purchases", "previous_topics", "last_concern",
}


class XhlUserMemoryService:
    """记忆服务"""

    @staticmethod
    async def get_user_memories_services(
        query_db: AsyncSession,
        user_id: str,
        category: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        """查某用户所有记忆"""
        mems = await XhlUserMemoryDao.get_by_user(query_db, user_id, category=category)
        return [_format_memory(m) for m in mems]

    @staticmethod
    async def get_memory_detail_services(
        query_db: AsyncSession,
        memory_id: int,
    ) -> dict[str, Any] | None:
        mem = await XhlUserMemoryDao.get_by_id(query_db, memory_id)
        return _format_memory(mem) if mem else None

    @staticmethod
    async def create_memory_services(
        query_db: AsyncSession,
        memory_data: dict[str, Any],
    ) -> dict[str, Any]:
        if memory_data.get("memory_key") not in ALLOWED_MEMORY_KEYS:
            raise HTTPException(
                status_code=400,
                detail={
                    "code": "INVALID_KEY",
                    "message": f"memory_key 必须在白名单内: {', '.join(sorted(ALLOWED_MEMORY_KEYS))}",
                },
            )

        existing = await XhlUserMemoryDao.get_by_user_key(
            query_db, memory_data["user_id"], memory_data["memory_key"]
        )
        if existing:
            raise HTTPException(
                status_code=400,
                detail={"code": "KEY_EXISTS", "message": "该记忆键已存在，请用编辑接口"},
            )

        mem = await XhlUserMemoryDao.create(query_db, **memory_data)
        logger.info(f"[xhl] 新增记忆: user={mem.user_id} key={mem.memory_key}")
        return _format_memory(mem)

    @staticmethod
    async def update_memory_services(
        query_db: AsyncSession,
        memory_id: int,
        memory_data: dict[str, Any],
    ) -> dict[str, Any] | None:
        mem = await XhlUserMemoryDao.update(query_db, memory_id, **memory_data)
        if mem:
            logger.info(f"[xhl] 编辑记忆: id={memory_id} key={mem.memory_key}")
        return _format_memory(mem) if mem else None

    @staticmethod
    async def delete_memory_services(query_db: AsyncSession, memory_id: int) -> bool:
        ok = await XhlUserMemoryDao.delete(query_db, memory_id)
        if ok:
            logger.info(f"[xhl] 删除记忆: id={memory_id}")
        return ok

    @staticmethod
    async def extract_from_conversation_services(
        query_db: AsyncSession,
        user_id: str,
        messages: list[str],
    ) -> dict[str, Any]:
        """
        从对话提取记忆（关键词匹配版本）

        生产应该用 LLM 分类提取，这里先用规则 + 关键词。
        """
        text = " ".join(messages).lower()
        extracted = []

        # 年龄
        age_match = re.search(r'(\d{2,3})\s*岁', text)
        if age_match:
            await XhlUserMemoryDao.upsert(
                query_db, user_id, "age", age_match.group(1), category="profile", source="extracted", confidence=0.9
            )
            extracted.append({"key": "age", "value": age_match.group(1)})

        # 城市
        city_match = re.search(r'(北京|上海|广州|深圳|杭州|成都|武汉|南京|西安|重庆|天津|苏州)', text)
        if city_match:
            await XhlUserMemoryDao.upsert(
                query_db, user_id, "city", city_match.group(1), category="profile", source="extracted", confidence=0.85
            )
            extracted.append({"key": "city", "value": city_match.group(1)})

        # 健康状况
        health_keywords = {
            "高血压": "health_conditions",
            "糖尿病": "health_conditions",
            "骨质疏松": "health_conditions",
            "关节": "health_conditions",
            "失眠": "health_conditions",
            "胃病": "health_conditions",
        }
        for kw, key in health_keywords.items():
            if kw in text:
                existing = await XhlUserMemoryDao.get_by_user_key(query_db, user_id, key)
                old_value = existing.memory_value if existing else ""
                new_value = (old_value + "," if old_value else "") + kw
                await XhlUserMemoryDao.upsert(
                    query_db, user_id, key, new_value, category="health", source="extracted", confidence=0.8
                )
                extracted.append({"key": key, "value": kw, "appended": True})

        # 偏好品牌（从对话中提到）
        brand_match = re.search(r'(汤臣倍健|养生堂|同仁堂|哈药|葵花|江中|云南白药|九芝堂)', text)
        if brand_match:
            await XhlUserMemoryDao.upsert(
                query_db, user_id, "preferred_brands", brand_match.group(1),
                category="preference", source="extracted", confidence=0.75
            )
            extracted.append({"key": "preferred_brands", "value": brand_match.group(1)})

        return {
            "userId": user_id,
            "extracted": extracted,
            "count": len(extracted),
        }


def _format_memory(m) -> dict[str, Any]:
    return {
        "id": m.id,
        "userId": m.user_id,
        "memoryKey": m.memory_key,
        "memoryValue": m.memory_value or "",
        "category": m.category or "profile",
        "source": m.source,
        "confidence": float(m.confidence) if m.confidence else 1.0,
        "isActive": m.is_active,
        "createdAt": m.created_at.isoformat() if m.created_at else None,
        "updatedAt": m.updated_at.isoformat() if m.updated_at else None,
    }
