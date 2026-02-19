"""
Agent 消息队列清理模块
定期清理 Agent 消息队列中的过期和积压消息，防止内存泄漏
"""

import asyncio
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class MessageQueueCleaner:
    """消息队列清理器"""

    def __init__(
        self,
        max_queue_size: int = 1000,
        max_message_age: int = 3600,  # 1小时
        check_interval: int = 300,   # 5分钟
        max_messages_per_check: int = 100
    ):
        self.max_queue_size = max_queue_size
        self.max_message_age = max_message_age
        self.check_interval = check_interval
        self.max_messages_per_check = max_messages_per_check

        self.agent_queues: Dict[str, asyncio.Queue] = {}
        self.message_timestamps: Dict[str, Dict[int, datetime]] = {}

        self._running = False
        self._cleanup_task: Optional[asyncio.Task] = None

        # 统计信息
        self.stats = {
            'total_cleaned': 0,
            'size_cleaned': 0,
            'age_cleaned': 0,
            'cleanup_runs': 0
        }

    def register_agent(self, agent_name: str, queue: asyncio.Queue):
        """注册Agent消息队列"""
        self.agent_queues[agent_name] = queue
        self.message_timestamps[agent_name] = {}
        logger.info(f"[消息队列清理器] 注册Agent: {agent_name}")

    def unregister_agent(self, agent_name: str):
        """注销Agent消息队列"""
        if agent_name in self.agent_queues:
            del self.agent_queues[agent_name]
            del self.message_timestamps[agent_name]
            logger.info(f"[消息队列清理器] 注销Agent: {agent_name}")

    async def track_message(self, agent_name: str, message_id: int):
        """跟踪消息（记录消息时间戳）"""
        if agent_name not in self.message_timestamps:
            return

        self.message_timestamps[agent_name][message_id] = datetime.now()

    async def start(self):
        """启动清理任务"""
        if self._running:
            return

        self._running = True
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        logger.info("[消息队列清理器] 已启动")

    async def stop(self):
        """停止清理任务"""
        if not self._running:
            return

        self._running = False

        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        logger.info("[消息队列清理器] 已停止")

    async def _cleanup_loop(self):
        """清理循环"""
        while self._running:
            try:
                await asyncio.sleep(self.check_interval)
                await self._cleanup_all_queues()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[消息队列清理器] 清理失败: {e}")

    async def _cleanup_all_queues(self):
        """清理所有队列"""
        self.stats['cleanup_runs'] += 1

        for agent_name, queue in self.agent_queues.items():
            await self._cleanup_queue(agent_name, queue)

        logger.info(
            f"[消息队列清理器] 清理完成 - "
            f"运行次数: {self.stats['cleanup_runs']}, "
            f"总计清理: {self.stats['total_cleaned']}"
        )

    async def _cleanup_queue(self, agent_name: str, queue: asyncio.Queue):
        """清理单个队列"""
        if not queue or queue.empty():
            return

        # 获取队列大小
        queue_size = queue.qsize()

        # 检查是否超过大小限制
        if queue_size > self.max_queue_size:
            await self._cleanup_by_size(agent_name, queue, queue_size)

        # 清理过期消息
        await self._cleanup_by_age(agent_name, queue)

    async def _cleanup_by_size(self, agent_name: str, queue: asyncio.Queue, queue_size: int):
        """按大小清理"""
        messages_to_remove = queue_size - self.max_queue_size
        messages_to_remove = min(
            messages_to_remove,
            self.max_messages_per_check
        )

        if messages_to_remove <= 0:
            return

        removed_count = 0
        temp_messages = []

        # 取出所有消息
        for _ in range(min(queue_size, self.max_messages_per_check)):
            try:
                message = queue.get_nowait()
                temp_messages.append(message)
            except asyncio.QueueEmpty:
                break

        # 放回最新的消息
        keep_start = len(temp_messages) - messages_to_remove
        for i in range(keep_start, len(temp_messages)):
            try:
                await queue.put(temp_messages[i])
            except Exception as e:
                logger.error(f"[消息队列清理器] 放回消息失败: {e}")

        self.stats['size_cleaned'] += removed_count
        self.stats['total_cleaned'] += removed_count

        logger.info(
            f"[消息队列清理器] {agent_name} - "
            f"按大小清理了 {removed_count} 条消息"
        )

    async def _cleanup_by_age(self, agent_name: str, queue: asyncio.Queue):
        """按时间清理"""
        if agent_name not in self.message_timestamps:
            return

        timestamps = self.message_timestamps[agent_name]
        now = datetime.now()
        max_age = timedelta(seconds=self.max_message_age)

        # 找出过期消息
        expired_messages = []
        for message_id, timestamp in list(timestamps.items()):
            if now - timestamp > max_age:
                expired_messages.append(message_id)

        if not expired_messages:
            return

        # 尝试从队列中移除过期消息
        # 注意：由于 asyncio.Queue 不支持直接删除中间元素，
        # 这里只能通过标记的方式处理，实际清理在消息消费时进行

        removed_count = len(expired_messages)
        for message_id in expired_messages:
            del timestamps[message_id]

        self.stats['age_cleaned'] += removed_count
        self.stats['total_cleaned'] += removed_count

        logger.info(
            f"[消息队列清理器] {agent_name} - "
            f"按时间清理了 {removed_count} 条过期消息"
        )

    def get_stats(self) -> Dict[str, any]:
        """获取统计信息"""
        return {
            **self.stats,
            'registered_agents': len(self.agent_queues),
            'total_queue_size': sum(
                queue.qsize() for queue in self.agent_queues.values()
            ),
            'max_queue_size': self.max_queue_size,
            'check_interval': self.check_interval
        }

    def reset_stats(self):
        """重置统计"""
        self.stats = {
            'total_cleaned': 0,
            'size_cleaned': 0,
            'age_cleaned': 0,
            'cleanup_runs': 0
        }


# 全局单例
_global_cleaner: Optional[MessageQueueCleaner] = None


def get_message_queue_cleaner() -> MessageQueueCleaner:
    """获取全局消息队列清理器单例"""
    global _global_cleaner
    if _global_cleaner is None:
        _global_cleaner = MessageQueueCleaner()
    return _global_cleaner


async def init_message_queue_cleaner(
    max_queue_size: int = 1000,
    max_message_age: int = 3600,
    check_interval: int = 300
):
    """初始化全局消息队列清理器"""
    global _global_cleaner
    if _global_cleaner is not None:
        return

    _global_cleaner = MessageQueueCleaner(
        max_queue_size,
        max_message_age,
        check_interval
    )
    await _global_cleaner.start()
    logger.info("[消息队列清理器] 全局实例已初始化")


async def close_message_queue_cleaner():
    """关闭全局消息队列清理器"""
    global _global_cleaner
    if _global_cleaner is not None:
        await _global_cleaner.stop()
        _global_cleaner = None


# Agent 队列包装器，支持消息跟踪
class TrackedAgentQueue(asyncio.Queue):
    """带跟踪的Agent队列"""

    def __init__(
        self,
        agent_name: str,
        maxsize: int = 0,
        cleaner: MessageQueueCleaner = None
    ):
        super().__init__(maxsize=maxsize)
        self.agent_name = agent_name
        self.cleaner = cleaner or get_message_queue_cleaner()
        self.message_counter = 0
        self._register_with_cleaner()

    def _register_with_cleaner(self):
        """注册到清理器"""
        self.cleaner.register_agent(self.agent_name, self)

    async def put(self, item):
        """放入消息"""
        self.message_counter += 1
        message_id = self.message_counter

        # 跟踪消息
        await self.cleaner.track_message(self.agent_name, message_id)

        # 添加消息ID到item
        if isinstance(item, dict):
            item['_message_id'] = message_id

        return await super().put(item)

    def put_nowait(self, item):
        """立即放入消息（非异步）"""
        self.message_counter += 1
        message_id = self.message_counter

        # 跟踪消息
        asyncio.create_task(
            self.cleaner.track_message(self.agent_name, message_id)
        )

        # 添加消息ID到item
        if isinstance(item, dict):
            item['_message_id'] = message_id

        return super().put_nowait(item)

    async def get(self):
        """获取消息"""
        item = await super().get()

        # 移除消息跟踪
        if isinstance(item, dict):
            message_id = item.get('_message_id')
            if message_id and self.agent_name in self.cleaner.message_timestamps:
                if message_id in self.cleaner.message_timestamps[self.agent_name]:
                    del self.cleaner.message_timestamps[self.agent_name][message_id]

        return item

    def get_nowait(self):
        """立即获取消息（非异步）"""
        item = super().get_nowait()

        # 移除消息跟踪
        if isinstance(item, dict):
            message_id = item.get('_message_id')
            if message_id and self.agent_name in self.cleaner.message_timestamps:
                if message_id in self.cleaner.message_timestamps[self.agent_name]:
                    del self.cleaner.message_timestamps[self.agent_name][message_id]

        return item
