"""
短缓存工具(秒级 TTL),用于看板类高频聚合查询。

设计目标:
1. Redis 可用时走 get/set,过期或不存在则回源并回写
2. Redis 不可用(连接失败/超时)时直接回源,不抛错、不影响业务
3. 支持传入 None(测试场景),等同于不走缓存
4. 自动 JSON 序列化(支持 dict / list / str / int / float / bool / None)

不要用于:
- 数据一致性敏感场景(必须用更强一致性的缓存)
- 大对象(> 1MB)
"""
from __future__ import annotations

import json
from typing import Any, Awaitable, Callable

from redis.exceptions import RedisError

from utils.log_util import logger


async def cached_get_or_set(
    redis: Any,
    key: str,
    ttl: int,
    loader: Callable[[], Awaitable[Any]],
) -> Any:
    """短缓存:命中返回缓存值,未命中/失败时执行 loader 并回写

    :param redis: redis 客户端(aioredis),传 None 时直接走 loader
    :param key:   缓存 key,建议带业务前缀,如 'xhl:dashboard:overview'
    :param ttl:   过期秒数
    :param loader: 缓存未命中时的回源函数(协程)
    """
    if redis is None:
        return await loader()

    # 读
    try:
        cached = await redis.get(key)
        if cached:
            return json.loads(cached)
    except (RedisError, json.JSONDecodeError) as e:
        logger.warning(f'[cache_short] 读缓存失败 key={key},降级回源: {e}')

    # 回源
    value = await loader()

    # 写
    try:
        await redis.set(key, json.dumps(value, default=str), ex=ttl)
    except RedisError as e:
        logger.warning(f'[cache_short] 写缓存失败 key={key},忽略: {e}')

    return value
