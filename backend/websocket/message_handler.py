"""
WebSocket 消息处理共享逻辑
抽取 WebSocket 连接中的通用消息处理逻辑
"""

import json
import logging
from typing import Dict, Optional, Callable, Any
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class MessageType(Enum):
    """消息类型枚举"""

    # 连接相关
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    HEARTBEAT = "heartbeat"

    # 认证相关
    AUTH = "auth"
    AUTH_SUCCESS = "auth_success"
    AUTH_FAILED = "auth_failed"

    # 项目相关
    PROJECT_STARTED = "project_started"
    PROJECT_COMPLETED = "project_completed"
    PROJECT_ERROR = "project_error"

    # Agent相关
    AGENT_UPDATE = "agent_update"
    AGENT_STARTED = "agent_started"
    AGENT_COMPLETED = "agent_completed"
    AGENT_ERROR = "agent_error"

    # 会议相关
    MEETING_STARTED = "meeting_started"
    MEETING_COMPLETED = "meeting_completed"
    MEETING_SUMMARY = "meeting_summary"
    MEETING_AGENDA = "meeting_agenda"

    # 文件相关
    FILE_GENERATED = "file_generated"
    FILE_ERROR = "file_error"

    # 日志相关
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"

    # 冲突相关
    CONFLICT_DETECTED = "conflict_detected"
    EXPERIENCE_SHARED = "experience_shared"

    # 任务相关
    TASK_REFRESH = "task_refresh"
    LOG_UPDATE = "log_update"
    REQUIREMENT_UPDATE = "requirement_update"


class WebSocketMessage:
    """WebSocket 消息封装"""

    def __init__(
        self,
        message_type: MessageType,
        data: Dict[str, Any] = None,
        timestamp: str = None
    ):
        self.type = message_type.value
        self.data = data or {}
        self.timestamp = timestamp or datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "type": self.type,
            "timestamp": self.timestamp,
            **self.data
        }


class MessageBuilder:
    """消息构建器，统一消息格式"""

    @staticmethod
    def create_heartbeat() -> Dict[str, Any]:
        """创建心跳消息"""
        return WebSocketMessage(MessageType.HEARTBEAT).to_dict()

    @staticmethod
    def create_connected(connection_id: str) -> Dict[str, Any]:
        """创建连接成功消息"""
        return WebSocketMessage(
            MessageType.CONNECTED,
            {"connection_id": connection_id}
        ).to_dict()

    @staticmethod
    def create_auth_success(connection_id: str) -> Dict[str, Any]:
        """创建认证成功消息"""
        return WebSocketMessage(
            MessageType.AUTH_SUCCESS,
            {"connection_id": connection_id}
        ).to_dict()

    @staticmethod
    def create_project_started(agents: list) -> Dict[str, Any]:
        """创建项目开始消息"""
        return WebSocketMessage(
            MessageType.PROJECT_STARTED,
            {"agents": agents}
        ).to_dict()

    @staticmethod
    def create_project_completed(
        project_id: str,
        output_path: str,
        artifacts: list
    ) -> Dict[str, Any]:
        """创建项目完成消息"""
        return WebSocketMessage(
            MessageType.PROJECT_COMPLETED,
            {
                "project_id": project_id,
                "output_path": output_path,
                "artifacts": artifacts
            }
        ).to_dict()

    @staticmethod
    def create_agent_update(
        agent_name: str,
        agent_role: str,
        status: str,
        current_task: str = None,
        progress: float = 0.0
    ) -> Dict[str, Any]:
        """创建Agent更新消息"""
        data = {
            "agent_name": agent_name,
            "agent_role": agent_role,
            "status": status,
            "progress": progress
        }
        if current_task:
            data["current_task"] = current_task

        return WebSocketMessage(MessageType.AGENT_UPDATE, data).to_dict()

    @staticmethod
    def create_info(message: str) -> Dict[str, Any]:
        """创建信息消息"""
        return WebSocketMessage(
            MessageType.INFO,
            {"message": message}
        ).to_dict()

    @staticmethod
    def create_error(message: str) -> Dict[str, Any]:
        """创建错误消息"""
        return WebSocketMessage(
            MessageType.ERROR,
            {"message": message}
        ).to_dict()

    @staticmethod
    def create_file_generated(
        filename: str,
        file_type: str = "code"
    ) -> Dict[str, Any]:
        """创建文件生成消息"""
        return WebSocketMessage(
            MessageType.FILE_GENERATED,
            {
                "filename": filename,
                "file_type": file_type
            }
        ).to_dict()

    @staticmethod
    def create_meeting_started(
        meeting_id: str,
        topic: str,
        agenda: list
    ) -> Dict[str, Any]:
        """创建会议开始消息"""
        return WebSocketMessage(
            MessageType.MEETING_STARTED,
            {
                "meeting_id": meeting_id,
                "topic": topic,
                "agenda": agenda
            }
        ).to_dict()

    @staticmethod
    def create_meeting_completed(
        meeting_id: str,
        summary: str
    ) -> Dict[str, Any]:
        """创建会议完成消息"""
        return WebSocketMessage(
            MessageType.MEETING_COMPLETED,
            {
                "meeting_id": meeting_id,
                "summary": summary
            }
        ).to_dict()


class MessageFilter:
    """消息过滤器，用于过滤和路由消息"""

    def __init__(self):
        self.filters: Dict[MessageType, Callable] = {}

    def register_filter(
        self,
        message_type: MessageType,
        filter_func: Callable[[Dict[str, Any]], bool]
    ):
        """注册消息过滤器"""
        self.filters[message_type] = filter_func

    def should_send(
        self,
        message: Dict[str, Any],
        enabled_types: set = None
    ) -> bool:
        """判断是否应该发送消息"""
        message_type = message.get("type")

        # 检查消息类型是否启用
        if enabled_types and message_type not in enabled_types:
            return False

        # 检查自定义过滤器
        if message_type in self.filters:
            try:
                enum_type = MessageType(message_type)
                if not self.filters[enum_type](message):
                    return False
            except ValueError:
                pass

        return True


class MessageQueue:
    """消息队列，用于缓冲和批量发送消息"""

    def __init__(self, max_size: int = 1000, flush_interval: float = 0.1):
        self.max_size = max_size
        self.flush_interval = flush_interval
        self.queue: list = []
        self.flush_callback: Optional[Callable] = None

    def set_flush_callback(self, callback: Callable):
        """设置刷新回调"""
        self.flush_callback = callback

    async def enqueue(self, message: Dict[str, Any]):
        """将消息加入队列"""
        self.queue.append(message)

        # 队列满时自动刷新
        if len(self.queue) >= self.max_size:
            await self.flush()

    async def flush(self):
        """刷新队列，发送所有消息"""
        if not self.queue or not self.flush_callback:
            return

        messages = self.queue.copy()
        self.queue.clear()

        try:
            await self.flush_callback(messages)
        except Exception as e:
            logger.error(f"[消息队列] 刷新失败: {e}")
            # 失败时将消息放回队列
            self.queue.extend(messages)

    async def start_auto_flush(self):
        """启动自动刷新"""
        import asyncio

        while True:
            await asyncio.sleep(self.flush_interval)
            if self.queue:
                await self.flush()


class UpdateCallback:
    """更新回调，统一处理各种更新"""

    def __init__(
        self,
        manager,
        project_id: str,
        db,
        enable_logging: bool = True,
        enable_cache: bool = True
    ):
        self.manager = manager
        self.project_id = project_id
        self.db = db
        self.enable_logging = enable_logging
        self.enable_cache = enable_cache
        self.message_builder = MessageBuilder()

    async def __call__(self, message: Dict[str, Any]):
        """处理更新消息"""
        msg_type = message.get("type")
        msg_text = message.get("message", message.get("agent_name", ""))

        # 广播消息
        await self.manager.broadcast_to_project(self.project_id, message)

        # 记录日志
        if self.enable_logging and self._should_log(msg_type):
            log_level = "error" if msg_type in ["error", "generation_failed"] else "info"
            await self.db.create_log(
                project_id=self.project_id,
                level=log_level,
                message=msg_text
            )

        # 缓存消息（用于某些需要持久化的消息）
        if self.enable_cache and self._should_cache(msg_type):
            await self._cache_message(message)

    def _should_log(self, msg_type: str) -> bool:
        """判断是否应该记录日志"""
        loggable_types = [
            "info", "agent_update", "error", "file_generated",
            "retry_attempt", "retry_failed", "generation_failed"
        ]
        return msg_type in loggable_types

    def _should_cache(self, msg_type: str) -> bool:
        """判断是否应该缓存消息"""
        cacheable_types = ["agent_update", "project_completed"]
        return msg_type in cacheable_types

    async def _cache_message(self, message: Dict[str, Any]):
        """缓存消息"""
        # 这里可以实现消息缓存逻辑
        pass


class MessageDispatcher:
    """消息分发器，将消息分发到不同的处理器"""

    def __init__(self):
        self.handlers: Dict[MessageType, Callable] = {}

    def register_handler(
        self,
        message_type: MessageType,
        handler: Callable[[Dict[str, Any]], Any]
    ):
        """注册消息处理器"""
        self.handlers[message_type] = handler

    async def dispatch(self, message: Dict[str, Any]):
        """分发消息"""
        message_type = message.get("type")

        try:
            enum_type = MessageType(message_type)
            if enum_type in self.handlers:
                await self.handlers[enum_type](message)
        except ValueError:
            logger.warning(f"[消息分发器] 未知消息类型: {message_type}")
        except Exception as e:
            logger.error(f"[消息分发器] 处理消息失败: {e}")


class WebSocketMessageHandler:
    """WebSocket 消息处理器（统一入口）"""

    def __init__(
        self,
        manager,
        project_id: str,
        db,
        enable_queue: bool = False,
        queue_max_size: int = 1000
    ):
        self.manager = manager
        self.project_id = project_id
        self.db = db
        self.message_builder = MessageBuilder()
        self.message_filter = MessageFilter()
        self.message_dispatcher = MessageDispatcher()

        self.enable_queue = enable_queue
        if enable_queue:
            self.message_queue = MessageQueue(max_size=queue_max_size)
            self.message_queue.set_flush_callback(self._flush_queue)

        self.update_callback = UpdateCallback(manager, project_id, db)

        # 注册默认处理器
        self._register_default_handlers()

    def _register_default_handlers(self):
        """注册默认消息处理器"""

        async def handle_agent_update(message):
            logger.info(f"[Agent更新] {message.get('agent_name')}: {message.get('status')}")

        async def handle_project_completed(message):
            logger.info(f"[项目完成] {self.project_id}: {message.get('output_path')}")

        async def handle_error(message):
            logger.error(f"[错误] {self.project_id}: {message.get('message')}")

        self.message_dispatcher.register_handler(
            MessageType.AGENT_UPDATE,
            handle_agent_update
        )
        self.message_dispatcher.register_handler(
            MessageType.PROJECT_COMPLETED,
            handle_project_completed
        )
        self.message_dispatcher.register_handler(
            MessageType.ERROR,
            handle_error
        )

    async def _flush_queue(self, messages: list):
        """刷新消息队列"""
        for message in messages:
            await self.manager.broadcast_to_project(self.project_id, message)

    async def send(self, message: Dict[str, Any]):
        """发送消息"""
        # 过滤消息
        if not self.message_filter.should_send(message):
            return

        # 队列模式
        if self.enable_queue:
            await self.message_queue.enqueue(message)
        else:
            # 直接发送
            await self.manager.broadcast_to_project(self.project_id, message)
            await self.update_callback(message)

    async def send_agent_update(
        self,
        agent_name: str,
        agent_role: str,
        status: str,
        current_task: str = None,
        progress: float = 0.0
    ):
        """发送Agent更新消息"""
        message = self.message_builder.create_agent_update(
            agent_name,
            agent_role,
            status,
            current_task,
            progress
        )
        await self.send(message)

    async def send_info(self, message: str):
        """发送信息消息"""
        msg = self.message_builder.create_info(message)
        await self.send(msg)

    async def send_error(self, message: str):
        """发送错误消息"""
        msg = self.message_builder.create_error(message)
        await self.send(msg)

    async def send_project_completed(
        self,
        output_path: str,
        artifacts: list
    ):
        """发送项目完成消息"""
        message = self.message_builder.create_project_completed(
            self.project_id,
            output_path,
            artifacts
        )
        await self.send(message)

    async def send_file_generated(self, filename: str, file_type: str = "code"):
        """发送文件生成消息"""
        message = self.message_builder.create_file_generated(filename, file_type)
        await self.send(message)
