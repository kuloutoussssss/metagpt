"""
缓存模块
使用内存缓存相似需求的生成结果，节省 API 调用成本
"""

import hashlib
import json
from typing import Optional, Dict, Any, List, Union
from datetime import datetime, timedelta
from pathlib import Path
import pickle
import logging

# 使用根 logger，确保日志能正常输出
logger = logging.getLogger()


class CacheManager:
    """缓存管理器"""

    def __init__(self, cache_dir: str = None, max_size: int = 1000, ttl: int = 86400):
        """
        初始化缓存管理器

        Args:
            cache_dir: 缓存目录，默认为 backend/data/cache
            max_size: 最大缓存条目数
            ttl: 缓存过期时间（秒），默认 24 小时
        """
        if cache_dir is None:
            cache_dir = Path(__file__).parent.parent / "data" / "cache"

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.max_size = max_size
        self.ttl = ttl

        # 内存缓存
        self._memory_cache: Dict[str, Any] = {}
        self._cache_metadata: Dict[str, Dict[str, Any]] = {}

    def _generate_cache_key(self, prompt: str, system_prompt: str = None) -> str:
        """生成缓存键

        Args:
            prompt: 提示词
            system_prompt: 系统提示词

        Returns:
            缓存键（MD5 哈希）
        """
        content = f"{prompt}|{system_prompt or ''}"
        return hashlib.md5(content.encode()).hexdigest()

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
        normalized_requirement = self._normalize_requirement(requirement)
        similar_requirements = []

        # 遍历缓存元数据
        for cache_key, metadata in self._cache_metadata.items():
            if metadata.get("type") == "requirement":
                cached_requirement = metadata.get("requirement", "")
                similarity = self._calculate_similarity(normalized_requirement, cached_requirement)

                if similarity >= similarity_threshold:
                    similar_requirements.append({
                        "cache_key": cache_key,
                        "requirement": cached_requirement,
                        "similarity": similarity,
                        "created_at": metadata.get("created_at"),
                        "result": metadata.get("result")
                    })

        # 按相似度排序
        similar_requirements.sort(key=lambda x: x["similarity"], reverse=True)

        return similar_requirements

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

    def get(self, cache_key: str) -> Optional[Any]:
        """获取缓存

        Args:
            cache_key: 缓存键

        Returns:
            缓存值，如果不存在或已过期则返回 None
        """
        # 检查内存缓存
        if cache_key in self._memory_cache:
            # 检查是否过期
            metadata = self._cache_metadata.get(cache_key, {})
            if not self._is_expired(metadata):
                return self._memory_cache[cache_key]
            else:
                # 删除过期缓存
                self.delete(cache_key)

        # 检查磁盘缓存
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        if cache_file.exists():
            try:
                with open(cache_file, "rb") as f:
                    data = pickle.load(f)

                # 检查是否过期
                if not self._is_expired(data["metadata"]):
                    # 加载到内存缓存
                    self._memory_cache[cache_key] = data["value"]
                    self._cache_metadata[cache_key] = data["metadata"]
                    return data["value"]
                else:
                    # 删除过期缓存
                    cache_file.unlink()
            except Exception as e:
                print(f"[ERROR] 读取缓存文件失败: {e}")

        return None

    def set(
        self,
        cache_key: str,
        value: Any,
        metadata: Optional[Dict[str, Any]] = None,
        requirement: Optional[str] = None
    ):
        """设置缓存

        Args:
            cache_key: 缓存键
            value: 缓存值
            metadata: 元数据
            requirement: 需求文本（用于相似度计算）
        """
        now = datetime.now()

        # 准备元数据
        cache_metadata = metadata or {}
        cache_metadata.update({
            "created_at": now.isoformat(),
            "expires_at": (now + timedelta(seconds=self.ttl)).isoformat()
        })

        if requirement:
            cache_metadata["requirement"] = self._normalize_requirement(requirement)
            cache_metadata["type"] = "requirement"

        # 保存到内存缓存
        self._memory_cache[cache_key] = value
        self._cache_metadata[cache_key] = cache_metadata

        # 保存到磁盘
        try:
            cache_file = self.cache_dir / f"{cache_key}.pkl"
            data = {
                "value": value,
                "metadata": cache_metadata
            }
            with open(cache_file, "wb") as f:
                pickle.dump(data, f)

            # 检查缓存大小限制
            self._cleanup_cache()

        except Exception as e:
            print(f"[ERROR] 保存缓存文件失败: {e}")

    def _is_expired(self, metadata: Dict[str, Any]) -> bool:
        """检查缓存是否过期

        Args:
            metadata: 缓存元数据

        Returns:
            是否过期
        """
        expires_at = metadata.get("expires_at")
        if not expires_at:
            return False

        try:
            expire_time = datetime.fromisoformat(expires_at)
            return datetime.now() > expire_time
        except:
            return False

    def _cleanup_cache(self):
        """清理缓存"""
        # 清理过期缓存
        expired_keys = []
        for cache_key, metadata in self._cache_metadata.items():
            if self._is_expired(metadata):
                expired_keys.append(cache_key)

        for cache_key in expired_keys:
            self.delete(cache_key)

        # 如果超过最大缓存数量，删除最旧的缓存
        if len(self._memory_cache) > self.max_size:
            # 按创建时间排序
            sorted_keys = sorted(
                self._cache_metadata.keys(),
                key=lambda k: self._cache_metadata[k].get("created_at", "")
            )

            # 删除最旧的缓存
            keys_to_delete = sorted_keys[:len(self._memory_cache) - self.max_size]
            for cache_key in keys_to_delete:
                self.delete(cache_key)

    def delete(self, cache_key: str):
        """删除缓存

        Args:
            cache_key: 缓存键
        """
        # 删除内存缓存
        self._memory_cache.pop(cache_key, None)
        self._cache_metadata.pop(cache_key, None)

        # 删除磁盘缓存
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        if cache_file.exists():
            try:
                cache_file.unlink()
            except Exception as e:
                print(f"[ERROR] 删除缓存文件失败: {e}")

    def clear(self):
        """清空所有缓存"""
        # 清空内存缓存
        self._memory_cache.clear()
        self._cache_metadata.clear()

        # 清空磁盘缓存
        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                cache_file.unlink()
            except Exception as e:
                print(f"[ERROR] 删除缓存文件失败: {e}")

    def get_statistics(self) -> Dict[str, Any]:
        """获取缓存统计信息

        Returns:
            统计信息字典
        """
        now = datetime.now()
        expired_count = 0
        total_size = 0

        # 计算过期缓存数量
        for metadata in self._cache_metadata.values():
            if self._is_expired(metadata):
                expired_count += 1

        # 计算磁盘缓存大小
        for cache_file in self.cache_dir.glob("*.pkl"):
            total_size += cache_file.stat().st_size

        return {
            "cache_type": "memory",
            "total_entries": len(self._memory_cache),
            "expired_entries": expired_count,
            "active_entries": len(self._memory_cache) - expired_count,
            "max_size": self.max_size,
            "disk_size_mb": round(total_size / 1024 / 1024, 2),
            "cache_dir": str(self.cache_dir),
            "ttl_hours": round(self.ttl / 3600, 2)
        }




# 便捷函数
def cache_requirement_result(requirement: str, result: Any, metadata: Dict[str, Any] = None) -> str:
    """缓存需求结果

    Args:
        requirement: 需求文本
        result: 结果
        metadata: 元数据

    Returns:
        缓存键
    """
    cache_manager = get_cache_manager()
    # RedisCacheManager.set(prompt, response, system_prompt=None, metadata=None)
    # 使用 requirement 作为 prompt，result 作为 response
    cache_manager.set(requirement, result, metadata=metadata)
    return cache_manager._generate_cache_key(requirement)


def get_cached_requirement_result(requirement: str) -> Optional[Any]:
    """获取缓存的需求结果

    Args:
        requirement: 需求文本

    Returns:
        缓存的结果(response字段)，如果不存在则返回 None
    """
    cache_manager = get_cache_manager()
    # RedisCacheManager.get(prompt, system_prompt=None) 返回 {response, metadata, created_at}
    cached_data = cache_manager.get(requirement)
    if cached_data and isinstance(cached_data, dict):
        return cached_data.get('response')
    return cached_data


def get_similar_requirement_results(requirement: str, threshold: float = 0.85) -> List[Dict[str, Any]]:
    """获取相似需求的结果

    Args:
        requirement: 需求文本
        threshold: 相似度阈值

    Returns:
        相似需求结果列表
    """
    cache_manager = get_cache_manager()
    return cache_manager.get_similar_requirements(requirement, threshold)







# 全局缓存管理器实例
_cache_manager: Optional[Union['CacheManager', 'RedisCacheManager']] = None


def get_redis_cache_manager() -> Optional['RedisCacheManager']:
    """获取 Redis 缓存管理器

    Returns:
        Redis 缓存管理器实例，如果 Redis 不可用返回 None
    """
    import os
    from dotenv import load_dotenv

    # 直接从环境变量读取 Redis 配置，避免导入 config 导致的验证错误
    load_dotenv()

    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))
    redis_db = int(os.getenv("REDIS_DB", "0"))
    redis_password = os.getenv("REDIS_PASSWORD", "")
    redis_ttl = int(os.getenv("REDIS_TTL_SECONDS", "86400"))
    redis_max_connections = int(os.getenv("REDIS_MAX_CONNECTIONS", "10"))

    try:
        from redis_cache import RedisCacheManager

        redis_manager = RedisCacheManager(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            password=redis_password if redis_password else None,
            ttl=redis_ttl,
            max_connections=redis_max_connections
        )
        return redis_manager
    except Exception as e:
        logger.error(f"初始化 Redis 缓存失败: {e}")
        return None


def get_cache_manager(use_redis: bool = True) -> Union['CacheManager', 'RedisCacheManager']:
    """获取缓存管理器（支持 Redis 和内存缓存，智能降级）

    Args:
        use_redis: 是否优先使用 Redis，默认为 True

    Returns:
        缓存管理器实例
    """
    global _cache_manager
    
    # 如果已有缓存管理器，直接返回
    if _cache_manager is not None:
        return _cache_manager
    
    # 首先尝试获取 Redis 缓存管理器
    if use_redis:
        redis_manager = get_redis_cache_manager()
        if redis_manager and not redis_manager._use_memory_cache:
            logger.info("使用 Redis 缓存")
            _cache_manager = redis_manager
            return _cache_manager
        elif redis_manager and redis_manager._use_memory_cache:
            logger.info("Redis 不可用，降级为内存缓存")
        else:
            logger.info("未启用 Redis，使用内存缓存")
    else:
        logger.info("强制使用内存缓存")
    
    # 返回内存缓存管理器
    _cache_manager = CacheManager()
    return _cache_manager
