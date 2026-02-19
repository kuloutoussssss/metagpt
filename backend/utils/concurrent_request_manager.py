"""
并发请求管理器
统一管理异步并发请求，避免资源耗尽和请求风暴
"""

import asyncio
import logging
from typing import Callable, Any, Optional, Dict, List
from datetime import datetime
from collections import deque
from enum import Enum

logger = logging.getLogger(__name__)


class RequestLimiter:
    """请求限流器"""

    def __init__(
        self,
        max_concurrent: int = 10,
        max_per_second: int = 20
    ):
        self.max_concurrent = max_concurrent
        self.max_per_second = max_per_second
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.request_times = deque()
        self._lock = asyncio.Lock()

    async def acquire(self):
        """获取请求许可"""
        # 限制并发数
        await self.semaphore.acquire()

        # 限制每秒请求数
        async with self._lock:
            now = datetime.now()

            # 移除超过1秒的请求记录
            while self.request_times and (now - self.request_times[0]).total_seconds() >= 1:
                self.request_times.popleft()

            # 如果达到每秒限制，等待
            if len(self.request_times) >= self.max_per_second:
                oldest = self.request_times[0]
                wait_time = 1 - (now - oldest).total_seconds()
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
                    now = datetime.now()
                    # 重新清理
                    while self.request_times and (now - self.request_times[0]).total_seconds() >= 1:
                        self.request_times.popleft()

            self.request_times.append(now)

    def release(self):
        """释放请求许可"""
        self.semaphore.release()


class Priority(Enum):
    """请求优先级"""

    HIGH = 0      # 高优先级（如用户交互）
    NORMAL = 1    # 普通优先级（如数据查询）
    LOW = 2       # 低优先级（如后台任务）


class PendingRequest:
    """待处理请求"""

    def __init__(
        self,
        func: Callable,
        args: tuple = None,
        kwargs: dict = None,
        priority: Priority = Priority.NORMAL,
        timeout: float = 30.0
    ):
        self.func = func
        self.args = args or ()
        self.kwargs = kwargs or {}
        self.priority = priority
        self.timeout = timeout
        self.future = asyncio.Future()
        self.created_at = datetime.now()


class ConcurrentRequestManager:
    """并发请求管理器"""

    def __init__(
        self,
        max_concurrent: int = 10,
        max_queue_size: int = 100,
        max_per_second: int = 20
    ):
        self.max_concurrent = max_concurrent
        self.max_queue_size = max_queue_size
        self.request_limiter = RequestLimiter(max_concurrent, max_per_second)
        self.request_queue: List[PendingRequest] = []
        self.active_requests: Dict[asyncio.Task, PendingRequest] = {}
        self._queue_lock = asyncio.Lock()
        self._processing_task: Optional[asyncio.Task] = None
        self._running = False

        # 统计信息
        self.stats = {
            'total_requests': 0,
            'completed_requests': 0,
            'failed_requests': 0,
            'timeout_requests': 0,
            'rejected_requests': 0
        }

    async def start(self):
        """启动请求管理器"""
        if self._running:
            return

        self._running = True
        self._processing_task = asyncio.create_task(self._process_queue())
        logger.info("[并发请求管理器] 已启动")

    async def stop(self):
        """停止请求管理器"""
        if not self._running:
            return

        self._running = False

        # 取消队列中的请求
        async with self._queue_lock:
            for request in self.request_queue:
                if not request.future.done():
                    request.future.cancel()
            self.request_queue.clear()

        # 等待活跃请求完成
        if self._processing_task:
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass

        logger.info("[并发请求管理器] 已停止")

    async def submit(
        self,
        func: Callable,
        args: tuple = None,
        kwargs: dict = None,
        priority: Priority = Priority.NORMAL,
        timeout: float = 30.0
    ) -> Any:
        """提交请求"""
        request = PendingRequest(
            func,
            args,
            kwargs,
            priority,
            timeout
        )

        # 检查队列是否已满
        async with self._queue_lock:
            if len(self.request_queue) >= self.max_queue_size:
                self.stats['rejected_requests'] += 1
                logger.warning(f"[并发请求管理器] 队列已满，拒绝请求")
                raise RuntimeError("请求队列已满")

            # 按优先级插入队列
            inserted = False
            for i, req in enumerate(self.request_queue):
                if request.priority.value < req.priority.value:
                    self.request_queue.insert(i, request)
                    inserted = True
                    break

            if not inserted:
                self.request_queue.append(request)

            self.stats['total_requests'] += 1

        # 等待请求完成
        try:
            result = await asyncio.wait_for(request.future, timeout=timeout)
            return result
        except asyncio.TimeoutError:
            self.stats['timeout_requests'] += 1
            logger.error(f"[并发请求管理器] 请求超时: {func.__name__}")
            raise
        except asyncio.CancelledError:
            self.stats['failed_requests'] += 1
            raise

    async def _process_queue(self):
        """处理请求队列"""
        while self._running:
            try:
                # 从队列中获取请求
                async with self._queue_lock:
                    if not self.request_queue:
                        await asyncio.sleep(0.1)
                        continue

                    request = self.request_queue.pop(0)

                # 执行请求
                task = asyncio.create_task(
                    self._execute_request(request)
                )
                self.active_requests[task] = request

            except Exception as e:
                logger.error(f"[并发请求管理器] 处理队列失败: {e}")

    async def _execute_request(self, request: PendingRequest):
        """执行请求"""
        try:
            # 获取限流许可
            await self.request_limiter.acquire()

            try:
                # 执行函数
                result = await request.func(*request.args, **request.kwargs)

                # 设置结果
                if not request.future.done():
                    request.future.set_result(result)
                    self.stats['completed_requests'] += 1

            except Exception as e:
                # 设置异常
                if not request.future.done():
                    request.future.set_exception(e)
                    self.stats['failed_requests'] += 1
                    logger.error(f"[并发请求管理器] 请求执行失败: {e}")

            finally:
                # 释放限流许可
                self.request_limiter.release()

        finally:
            # 从活跃请求中移除
            task = asyncio.current_task()
            if task in self.active_requests:
                del self.active_requests[task]

    async def batch_submit(
        self,
        func_list: List[Callable],
        args_list: List[tuple] = None,
        kwargs_list: List[dict] = None,
        priority: Priority = Priority.NORMAL,
        timeout: float = 30.0
    ) -> List[Any]:
        """批量提交请求"""
        if args_list is None:
            args_list = [() for _ in func_list]
        if kwargs_list is None:
            kwargs_list = [{} for _ in func_list]

        # 创建所有请求任务
        tasks = []
        for func, args, kwargs in zip(func_list, args_list, kwargs_list):
            task = self.submit(func, args, kwargs, priority, timeout)
            tasks.append(task)

        # 等待所有任务完成
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            **self.stats,
            'queue_size': len(self.request_queue),
            'active_requests': len(self.active_requests),
            'concurrent_limit': self.max_concurrent,
            'queue_limit': self.max_queue_size
        }

    async def cancel_all(self):
        """取消所有请求"""
        # 取消队列中的请求
        async with self._queue_lock:
            for request in self.request_queue:
                if not request.future.done():
                    request.future.cancel()
            self.request_queue.clear()

        # 取消活跃请求
        for task, request in self.active_requests.items():
            if not request.future.done():
                request.future.cancel()
            task.cancel()


# 全局单例
_global_manager: Optional[ConcurrentRequestManager] = None


def get_request_manager() -> ConcurrentRequestManager:
    """获取全局请求管理器单例"""
    global _global_manager
    if _global_manager is None:
        _global_manager = ConcurrentRequestManager()
    return _global_manager


async def init_request_manager(
    max_concurrent: int = 10,
    max_queue_size: int = 100,
    max_per_second: int = 20
):
    """初始化全局请求管理器"""
    global _global_manager
    if _global_manager is not None:
        return

    _global_manager = ConcurrentRequestManager(
        max_concurrent,
        max_queue_size,
        max_per_second
    )
    await _global_manager.start()
    logger.info(f"[并发请求管理器] 全局实例已初始化")


async def close_request_manager():
    """关闭全局请求管理器"""
    global _global_manager
    if _global_manager is not None:
        await _global_manager.stop()
        _global_manager = None


# 装饰器
def managed_request(priority: Priority = Priority.NORMAL, timeout: float = 30.0):
    """请求管理装饰器"""

    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            manager = get_request_manager()
            return await manager.submit(
                func,
                args,
                kwargs,
                priority,
                timeout
            )

        return wrapper

    return decorator


def batch_request(priority: Priority = Priority.NORMAL, timeout: float = 30.0):
    """批量请求装饰器"""

    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            manager = get_request_manager()
            # 假设参数是一个列表
            if not isinstance(args[0], list):
                return await func(*args, **kwargs)

            func_list = [func] * len(args[0])
            args_list = [(item,) + args[1:] for item in args[0]]

            results = await manager.batch_submit(
                func_list,
                args_list,
                [kwargs] * len(args[0]),
                priority,
                timeout
            )
            return results

        return wrapper

    return decorator
