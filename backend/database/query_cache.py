"""
查询结果缓存层
提供统一的缓存接口，支持多种缓存策略和过期策略
"""

import json
import hashlib
import logging
from typing import Any, Optional, Callable, Dict, List
from datetime import datetime, timedelta
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class CacheStrategy(ABC):
    """缓存策略抽象类"""

    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        pass

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = 300):
        """设置缓存"""
        pass

    @abstractmethod
    async def delete(self, key: str):
        """删除缓存"""
        pass

    @abstractmethod
    async def clear(self):
        """清空缓存"""
        pass


class InMemoryCacheStrategy(CacheStrategy):
    """内存缓存策略"""

    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}

    async def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if key not in self._cache:
            return None

        entry = self._cache[key]

        # 检查是否过期
        if datetime.now() > entry['expires_at']:
            del self._cache[key]
            return None

        return entry['value']

    async def set(self, key: str, value: Any, ttl: int = 300):
        """设置缓存"""
        self._cache[key] = {
            'value': value,
            'expires_at': datetime.now() + timedelta(seconds=ttl),
            'created_at': datetime.now()
        }

    async def delete(self, key: str):
        """删除缓存"""
        if key in self._cache:
            del self._cache[key]

    async def clear(self):
        """清空缓存"""
        self._cache.clear()


class QueryCache:
    """查询缓存管理器"""

    def __init__(
        self,
        strategy: CacheStrategy = None,
        default_ttl: int = 300,
        max_size: int = 10000
    ):
        self.strategy = strategy or InMemoryCacheStrategy()
        self.default_ttl = default_ttl
        self.max_size = max_size
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }

    def _generate_cache_key(
        self,
        prefix: str,
        *args,
        **kwargs
    ) -> str:
        """生成缓存键"""
        # 将参数序列化为字符串
        key_parts = [prefix]

        for arg in args:
            key_parts.append(str(arg))

        for k, v in sorted(kwargs.items()):
            key_parts.append(f"{k}={v}")

        key_string = ":".join(key_parts)

        # 使用MD5生成短键
        hash_obj = hashlib.md5(key_string.encode())
        return f"cache:{hash_obj.hexdigest()}"

    async def get(self, prefix: str, *args, **kwargs) -> Optional[Any]:
        """获取缓存"""
        key = self._generate_cache_key(prefix, *args, **kwargs)
        result = await self.strategy.get(key)

        if result is not None:
            self.stats['hits'] += 1
            logger.debug(f"[缓存命中] {prefix}")
        else:
            self.stats['misses'] += 1
            logger.debug(f"[缓存未命中] {prefix}")

        return result

    async def set(
        self,
        prefix: str,
        value: Any,
        ttl: int = None,
        *args,
        **kwargs
    ):
        """设置缓存"""
        key = self._generate_cache_key(prefix, *args, **kwargs)
        ttl = ttl or self.default_ttl

        await self.strategy.set(key, value, ttl)
        self.stats['sets'] += 1
        logger.debug(f"[缓存设置] {prefix}, TTL: {ttl}s")

    async def delete(self, prefix: str, *args, **kwargs):
        """删除缓存"""
        key = self._generate_cache_key(prefix, *args, **kwargs)
        await self.strategy.delete(key)
        self.stats['deletes'] += 1
        logger.debug(f"[缓存删除] {prefix}")

    async def invalidate_prefix(self, prefix: str):
        """使指定前缀的所有缓存失效"""
        # 这个功能需要strategy支持，这里简化处理
        logger.debug(f"[缓存失效] 前缀: {prefix}")
        await self.strategy.clear()

    def get_stats(self) -> Dict[str, int]:
        """获取缓存统计"""
        hit_rate = (
            self.stats['hits'] / (self.stats['hits'] + self.stats['misses']) * 100
            if (self.stats['hits'] + self.stats['misses']) > 0
            else 0
        )
        return {
            **self.stats,
            'hit_rate': round(hit_rate, 2)
        }

    def reset_stats(self):
        """重置统计"""
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }


def cached_query(prefix: str, ttl: int = 300):
    """缓存查询装饰器"""

    def decorator(func: Callable):
        async def wrapper(self, *args, **kwargs):
            # 尝试从缓存获取
            cache_key = f"{prefix}:{self.__class__.__name__}"

            # 如果实例有query_cache属性，使用它
            if hasattr(self, 'query_cache'):
                cache_manager = self.query_cache
                result = await cache_manager.get(cache_key, *args, **kwargs)

                if result is not None:
                    return result

            # 执行查询
            result = await func(self, *args, **kwargs)

            # 将结果存入缓存
            if hasattr(self, 'query_cache'):
                await cache_manager.set(
                    cache_key,
                    result,
                    ttl=ttl,
                    *args,
                    **kwargs
                )

            return result

        return wrapper

    return decorator


class CachedQueryMixin:
    """缓存查询混入类"""

    def __init__(self, query_cache: QueryCache = None):
        self.query_cache = query_cache or QueryCache()

    async def invalidate_all_caches(self):
        """使所有缓存失效"""
        await self.query_cache.invalidate_prefix("")

    async def get_cache_stats(self) -> Dict[str, int]:
        """获取缓存统计"""
        return self.query_cache.get_stats()

    async def reset_cache_stats(self):
        """重置缓存统计"""
        self.query_cache.reset_stats()


# 预定义的缓存键前缀
class CacheKeys:
    """缓存键常量"""

    # 项目相关
    PROJECT_LIST = "project:list"
    PROJECT_DETAIL = "project:detail"
    PROJECT_STATUS = "project:status"

    # 任务相关
    TASK_LIST = "task:list"
    TASK_DETAIL = "task:detail"
    TASK_STATUS = "task:status"
    TASK_BATCH = "task:batch"

    # Agent相关
    AGENT_LIST = "agent:list"
    AGENT_STATUS = "agent:status"

    # 日志相关
    LOG_LIST = "log:list"
    LOG_SEARCH = "log:search"

    # 记忆相关
    MEMORY_LIST = "memory:list"
    MEMORY_SEARCH = "memory:search"

    # 对话相关
    CONVERSATION_LIST = "conversation:list"
    CONVERSATION_CONTEXT = "conversation:context"

    # 文件相关
    ARTIFACT_LIST = "artifact:list"
    ARTIFACT_CONTENT = "artifact:content"

    # 统计相关
    STATISTICS = "statistics"
    PERFORMANCE = "performance"
