"""
性能监控工具
用于跟踪函数执行时间，帮助识别性能瓶颈
"""
import time
import logging
from functools import wraps
from typing import Callable, Any

logger = logging.getLogger(__name__)


def monitor_performance(func: Callable) -> Callable:
    """
    性能监控装饰器

    记录函数执行时间，如果执行时间超过阈值则记录警告

    Args:
        func: 要监控的函数

    Returns:
        包装后的函数
    """
    @wraps(func)
    async def async_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            return result
        finally:
            elapsed_time = time.time() - start_time
            if elapsed_time > 1.0:  # 超过1秒记录警告
                logger.warning(
                    f"[性能监控] {func.__name__} 执行时间: {elapsed_time:.2f}秒"
                )
            else:
                logger.debug(
                    f"[性能监控] {func.__name__} 执行时间: {elapsed_time:.2f}秒"
                )

    @wraps(func)
    def sync_wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            elapsed_time = time.time() - start_time
            if elapsed_time > 1.0:  # 超过1秒记录警告
                logger.warning(
                    f"[性能监控] {func.__name__} 执行时间: {elapsed_time:.2f}秒"
                )
            else:
                logger.debug(
                    f"[性能监控] {func.__name__} 执行时间: {elapsed_time:.2f}秒"
                )

    # 根据函数是否是协程函数返回相应的包装器
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    return sync_wrapper


class PerformanceMonitor:
    """性能监控器类"""

    def __init__(self, name: str, warning_threshold: float = 1.0):
        """
        初始化性能监控器

        Args:
            name: 监控器名称
            warning_threshold: 警告阈值（秒）
        """
        self.name = name
        self.warning_threshold = warning_threshold
        self._start_time = None
        self._elapsed_times = []

    def __enter__(self):
        """进入上下文"""
        self._start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文"""
        if self._start_time is not None:
            elapsed_time = time.time() - self._start_time
            self._elapsed_times.append(elapsed_time)

            if elapsed_time > self.warning_threshold:
                logger.warning(
                    f"[性能监控] {self.name} 执行时间: {elapsed_time:.2f}秒"
                )
            else:
                logger.debug(
                    f"[性能监控] {self.name} 执行时间: {elapsed_time:.2f}秒"
                )

    def get_average_time(self) -> float:
        """获取平均执行时间"""
        if not self._elapsed_times:
            return 0.0
        return sum(self._elapsed_times) / len(self._elapsed_times)

    def get_max_time(self) -> float:
        """获取最大执行时间"""
        if not self._elapsed_times:
            return 0.0
        return max(self._elapsed_times)

    def get_min_time(self) -> float:
        """获取最小执行时间"""
        if not self._elapsed_times:
            return 0.0
        return min(self._elapsed_times)

    def get_stats(self) -> dict:
        """获取统计信息"""
        if not self._elapsed_times:
            return {
                "count": 0,
                "average": 0.0,
                "max": 0.0,
                "min": 0.0
            }
        return {
            "count": len(self._elapsed_times),
            "average": self.get_average_time(),
            "max": self.get_max_time(),
            "min": self.get_min_time()
        }
