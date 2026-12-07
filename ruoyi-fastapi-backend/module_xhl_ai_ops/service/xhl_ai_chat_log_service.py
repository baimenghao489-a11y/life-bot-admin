"""
馨乐惠 AI 对话日志 — Service 层
"""
from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from module_xhl_ai_ops.dao.xhl_ai_chat_log_dao import XhlAiChatMessageDao, XhlAiChatSessionDao
from module_xhl_ai_ops.dao.xhl_ai_token_usage_dao import XhlAiTokenUsageDao
from module_xhl_ai_ops.entity.do.xhl_product_do import XhlProduct
from sqlalchemy import select
from utils.log_util import logger


class XhlAiChatLogService:
    """AI 对话日志服务（admin 视角）"""

    @staticmethod
    async def get_session_list_services(
        query_db: AsyncSession,
        page_query: dict[str, Any],
    ) -> dict[str, Any]:
        """分页查询会话(DAO 已完成 token 聚合与序列化)"""
        page_num = page_query.get("page_num", 1)
        page_size = page_query.get("page_size", 20)
        rows, total = await XhlAiChatSessionDao.get_session_list(
            query_db,
            page_num=page_num,
            page_size=page_size,
            user_id=page_query.get("user_id"),
            keyword=page_query.get("keyword"),
            begin_time=page_query.get("begin_time"),
            end_time=page_query.get("end_time"),
        )
        # PageResponseModel 需要 pageNum/pageSize/total/hasNext 全部字段
        return {
            "rows": rows,
            "total": total,
            "pageNum": page_num,
            "pageSize": page_size,
            "hasNext": (page_num * page_size) < total,
        }

    @staticmethod
    async def get_session_detail_services(
        query_db: AsyncSession,
        conversation_id: str,
    ) -> dict[str, Any] | None:
        """查会话详情 + 所有消息 + 累计 token/费用 + 推荐商品详情"""
        sess = await XhlAiChatSessionDao.get_session_by_id(query_db, conversation_id)
        if not sess:
            return None

        msgs = await XhlAiChatMessageDao.get_messages_by_conversation(query_db, conversation_id)
        token_agg = await XhlAiTokenUsageDao.get_conversation_aggregate(query_db, conversation_id)

        # 聚合消息里的 productIds,一次性查商品详情
        product_ids: set[str] = set()
        for m in msgs:
            for pid in (m.product_ids or []):
                if pid:
                    product_ids.add(str(pid))
        product_map: dict[str, dict[str, Any]] = {}
        if product_ids:
            prod_rows = (await query_db.execute(
                select(XhlProduct).where(XhlProduct.sku_id.in_(product_ids))
            )).scalars().all()
            for p in prod_rows:
                product_map[p.sku_id] = {
                    "skuId": p.sku_id,
                    "name": p.name,
                    "brand": p.brand,
                    "category": p.category,
                    "price": float(p.price or 0),
                    "originalPrice": float(p.original_price or 0),
                    "imageUrl": p.image_url,
                }

        return {
            "session": {
                "id": sess.id,
                "conversationId": sess.conversation_id,
                "userId": sess.user_id,
                "userNickname": sess.user_nickname,
                "title": sess.title,
                "scene": sess.scene,
                "messageCount": sess.message_count,
                "firstMessage": sess.first_message,
                "lastMessageAt": sess.last_message_at.isoformat() if sess.last_message_at else None,
                "createdAt": sess.created_at.isoformat() if sess.created_at else None,
            },
            "tokenAggregate": token_agg,
            # 推荐商品(去重),给前端一个汇总展示
            "products": [
                product_map[pid] for pid in product_ids if pid in product_map
            ],
            "messages": [
                {
                    "id": m.id,
                    "conversationId": m.conversation_id,
                    "role": m.role,
                    "content": m.content,
                    "productIds": m.product_ids or [],
                    "tokenUsage": m.token_usage,
                    "durationMs": m.duration_ms,
                    "createdAt": m.created_at.isoformat() if m.created_at else None,
                }
                for m in msgs
            ],
        }

    @staticmethod
    async def delete_session_services(
        query_db: AsyncSession,
        conversation_id: str,
    ) -> bool:
        """删除会话"""
        ok = await XhlAiChatSessionDao.delete_session(query_db, conversation_id)
        if ok:
            logger.info(f"[xhl] 删除 AI 对话会话: {conversation_id[:8]}")
        return ok

    @staticmethod
    async def delete_sessions_batch_services(
        query_db: AsyncSession,
        conversation_ids: list[str],
    ) -> int:
        """批量删除会话"""
        deleted = await XhlAiChatSessionDao.delete_sessions_batch(query_db, conversation_ids)
        if deleted:
            logger.info(f"[xhl] 批量删除 AI 对话会话: {deleted} 个")
        return deleted

    @staticmethod
    async def get_overview_services(query_db: AsyncSession) -> dict[str, Any]:
        """总览统计"""
        return await XhlAiChatSessionDao.get_overview_stats(query_db)
