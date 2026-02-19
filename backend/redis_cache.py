
"""
Redis 缓存模块
使用 Redis 进行高性能缓存
"""
import json
import hashlib
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None

logger = logging.getLogger(__name__)


class RedisCacheManager:
    """Redis 缓存管理器"""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        password: str = None,
        ttl: int = 86400,
        max_connections: int = 10
    ):
        """
        初始化 Redis 缓存管理器

        Args:
            host: Redis 主机地址
            port: Redis 端口
            db: Redis 数据库编号
            password: Redis 密码
            ttl: 缓存过期时间（秒）
            max_connections: 最大连接数
        """
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.ttl = ttl
        self.max_connections = max_connections

        if not REDIS_AVAILABLE:
            logger.warning("Redis 模块未安装，将使用内存缓存")
            self._use_memory_cache = True
            self._memory_cache: Dict[str, Any] = {}
            return

        try:
            self._use_memory_cache = False
            self._redis_client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password if password else None,
                max_connections=max_connections,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5
            )
            # 测试连接
            self._redis_client.ping()
            logger.info(f"Redis 缓存已连接: {host}:{port}")
        except Exception as e:
            logger.error(f"Redis 连接失败: {e}，将使用内存缓存")
            self._use_memory_cache = True
            self._memory_cache: Dict[str, Any] = {}

    def _generate_cache_key(self, prompt: str, system_prompt: str = None) -> str:
        """
        生成缓存键

        Args:
            prompt: 提示词
            system_prompt: 系统提示词

        Returns:
            缓存键（MD5 哈希）
        """
        content = f"{prompt}|{system_prompt or ''}"
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, prompt: str, system_prompt: str = None) -> Optional[Dict[str, Any]]:
        """
        获取缓存

        Args:
            prompt: 提示词
            system_prompt: 系统提示词

        Returns:
            缓存的数据，如果不存在返回 None
        """
        cache_key = self._generate_cache_key(prompt, system_prompt)

        if self._use_memory_cache:
            return self._memory_cache.get(cache_key)

        try:
            cached_data = self._redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception as e:
            logger.error(f"Redis 获取缓存失败: {e}")
            return None

    def set(
        self,
        prompt: str,
        response: str,
        system_prompt: str = None,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        设置缓存

        Args:
            prompt: 提示词
            response: 响应内容
            system_prompt: 系统提示词
            metadata: 元数据

        Returns:
            是否设置成功
        """
        cache_key = self._generate_cache_key(prompt, system_prompt)
        cache_data = {
            "response": response,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat()
        }

        if self._use_memory_cache:
            self._memory_cache[cache_key] = cache_data
            return True

        try:
            self._redis_client.setex(
                cache_key,
                self.ttl,
                json.dumps(cache_data)
            )
            return True
        except Exception as e:
            logger.error(f"Redis 设置缓存失败: {e}")
            return False

    def get_similar(
        self,
        prompt: str,
        threshold: float = 0.85,
        limit: int = 5,
        system_prompt: str = None
    ) -> List[Dict[str, Any]]:
        """
        获取相似的缓存（基于简单的文本相似度）

        Args:
            prompt: 提示词
            threshold: 相似度阈值
            limit: 返回数量限制
            system_prompt: 系统提示词

        Returns:
            相似的缓存列表
        """
        if self._use_memory_cache:
            # 内存缓存模式下，简单返回所有缓存
            return list(self._memory_cache.values())[:limit]

        try:
            # Redis 模式匹配
            pattern = f"*{self._generate_cache_key(prompt, system_prompt)[:8]}*"
            keys = self._redis_client.keys(pattern)

            results = []
            for key in keys[:limit]:
                try:
                    cached_data = self._redis_client.get(key)
                    if cached_data:
                        results.append(json.loads(cached_data))
                except:
                    continue

            return results
        except Exception as e:
            logger.error(f"Redis 获取相似缓存失败: {e}")
            return []

    def _normalize_requirement(self, requirement: str) -> str:
        """标准化需求文本

        Args:
            requirement: 原始需求

        Returns:
            标准化后的需求
        """
        # 去除多余空格和换行
        normalized = " ".join(requirement.split())
        # 转换为小写
        normalized = normalized.lower()
        return normalized

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度（简单的 Jaccard 相似度）

        Args:
            text1: 文本1
            text2: 文本2

        Returns:
            相似度（0-1）
        """
        set1 = set(text1.split())
        set2 = set(text2.split())

        if not set1 or not set2:
            return 0.0

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        return intersection / union if union > 0 else 0.0

    def get_similar_requirements(
        self,
        requirement: str,
        similarity_threshold: float = 0.85
    ) -> List[Dict[str, Any]]:
        """查找相似需求

        Args:
            requirement: 需求文本
            similarity_threshold: 相似度阈值（0-1）

        Returns:
            相似需求列表
        """
        if self._use_memory_cache:
            # 内存缓存模式下，简单返回空列表
            # 因为 Redis 缓存模式的内存缓存只是备用，不保存元数据
            return []

        try:
            # Redis 模式：由于 Redis 不直接存储需求文本的元数据，
            # 这里返回空列表。如需 Redis 模式下的相似需求查找，
            # 需要额外的数据结构来存储需求文本
            return []
        except Exception as e:
            logger.error(f"Redis 获取相似需求失败: {e}")
            return []

    def clear(self, pattern: str = None) -> bool:
        """
        清除缓存

        Args:
            pattern: 键模式，如果为 None 则清除所有

        Returns:
            是否清除成功
        """
        if self._use_memory_cache:
            if pattern:
                keys_to_delete = [k for k in self._memory_cache.keys() if pattern in k]
                for key in keys_to_delete:
                    del self._memory_cache[key]
            else:
                self._memory_cache.clear()
            return True

        try:
            if pattern:
                keys = self._redis_client.keys(pattern)
                if keys:
                    self._redis_client.delete(*keys)
            else:
                self._redis_client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis 清除缓存失败: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取缓存统计信息

        Returns:
            统计信息字典
        """
        if self._use_memory_cache:
            return {
                "cache_type": "memory",
                "total_entries": len(self._memory_cache),
                "expired_entries": 0,
                "active_entries": len(self._memory_cache),
                "max_size": 999999999,  # 使用大数值代替 inf
                "disk_size_mb": 0,
                "cache_dir": "memory",
                "ttl_hours": round(self.ttl / 3600, 2) if hasattr(self, 'ttl') else 24
            }

        try:
            info = self._redis_client.info()
            total_keys = self._redis_client.dbsize()
            return {
                "cache_type": "redis",
                "total_entries": total_keys,
                "expired_entries": 0,
                "active_entries": total_keys,
                "max_size": 999999999,  # 使用大数值代替 inf
                "disk_size_mb": 0,
                "cache_dir": "redis",
                "ttl_hours": round(self.ttl / 3600, 2) if hasattr(self, 'ttl') else 24,
                "connected_clients": info.get('connected_clients', 0),
                "used_memory": info.get('used_memory_human', '0B'),
                "total_keys": total_keys
            }
        except Exception as e:
            logger.error(f"Redis 获取统计信息失败: {e}")
            return {
                "cache_type": "error",
                "total_entries": 0,
                "expired_entries": 0,
                "active_entries": 0,
                "max_size": 0,
                "disk_size_mb": 0,
                "cache_dir": "unknown",
                "ttl_hours": 0,
                "error": str(e)
            }

    def close(self):
        """关闭 Redis 连接"""
        if not self._use_memory_cache and hasattr(self, '_redis_client'):
            try:
                self._redis_client.close()
                logger.info("Redis 连接已关闭")
            except Exception as e:
                logger.error(f"Redis 关闭连接失败: {e}")
