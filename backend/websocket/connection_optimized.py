"""WebSocket 连接管理（优化版）"""
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime
from pathlib import Path
import json
import asyncio
from typing import Dict, Optional
from dataclasses import dataclass
from enum import Enum

# 导入重试工具
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.retry_utils import set_retry_callback
from utils.error_handler import ErrorHandler, WebSocketError, ErrorCode, ErrorSeverity
import logging
logger = logging.getLogger(__name__)
from agents.meeting_manager import get_meeting_manager, AgendaItem

manager_instance = None

# 用于跟踪项目的后台任务
project_tasks = {}


class ConnectionState(Enum):
    """连接状态枚举"""
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DISCONNECTING = "disconnecting"
    DISCONNECTED = "disconnected"
    ERROR = "error"


@dataclass
class ConnectionInfo:
    """连接信息"""
    websocket: WebSocket
    project_id: str
    state: ConnectionState
    connected_at: datetime
    last_heartbeat: datetime
    message_count: int = 0
    error_count: int = 0


class ConnectionManager:
    """WebSocket 连接管理器（优化版）"""
    def __init__(self):
        self.active_connections: Dict[str, ConnectionInfo] = {}
        self.heartbeat_interval = 30  # 心跳间隔（秒）
        self.max_heartbeat_misses = 3  # 最大心跳丢失次数
        self._heartbeat_task: Optional[asyncio.Task] = None
        self._heartbeat_started = False

    async def start_heartbeat_monitor(self):
        """启动心跳监控任务（需要在事件循环运行后调用）"""
        if self._heartbeat_started:
            return

        async def monitor():
            while True:
                await asyncio.sleep(self.heartbeat_interval)
                await self._check_heartbeats()

        self._heartbeat_task = asyncio.create_task(monitor())
        self._heartbeat_started = True

    def _start_heartbeat_monitor(self):
        """启动心跳监控任务（同步版本，用于向后兼容）"""
        # 不再在 __init__ 中启动，改为在事件循环启动后调用
        pass

    async def _check_heartbeats(self):
        """检查所有连接的心跳（优化版：使用并发处理）"""
        now = datetime.now()
        dead_connections = []
        heartbeat_tasks = []

        # 使用列表推导式快速筛选超时连接
        dead_connections = [
            conn_id for conn_id, conn_info in self.active_connections.items()
            if (now - conn_info.last_heartbeat).total_seconds() > 
               self.heartbeat_interval * self.max_heartbeat_misses
        ]

        # 为活跃连接创建心跳任务
        active_connections = {
            conn_id: conn_info 
            for conn_id, conn_info in self.active_connections.items() 
            if conn_id not in dead_connections
        }

        # 并发发送心跳
        async def send_heartbeat(conn_id, conn_info):
            try:
                await conn_info.websocket.send_json({
                    "type": "heartbeat",
                    "timestamp": now.isoformat()
                })
            except Exception as e:
                print(f"[WebSocket] 发送心跳失败: {e}")
                return conn_id
            return None

        # 并发执行所有心跳任务
        heartbeat_tasks = [
            send_heartbeat(conn_id, conn_info)
            for conn_id, conn_info in active_connections.items()
        ]

        # 等待所有心跳任务完成
        results = await asyncio.gather(*heartbeat_tasks, return_exceptions=True)

        # 收集发送失败的连接
        for result in results:
            if result is not None:
                dead_connections.append(result)

        # 并发清理断开的连接
        if dead_connections:
            cleanup_tasks = [
                self._cleanup_connection(conn_id)
                for conn_id in dead_connections
            ]
            await asyncio.gather(*cleanup_tasks, return_exceptions=True)

    async def _cleanup_connection(self, conn_id: str):
        """清理断开的连接"""
        if conn_id in self.active_connections:
            conn_info = self.active_connections[conn_id]
            conn_info.state = ConnectionState.DISCONNECTED

            try:
                await conn_info.websocket.close()
            except:
                pass

            del self.active_connections[conn_id]
            print(f"[WebSocket] 连接 {conn_id} 已清理")

    async def connect(self, websocket: WebSocket, project_id: str) -> str:
        """建立新连接"""
        await websocket.accept()

        conn_id = f"{project_id}_{datetime.now().timestamp()}"
        conn_info = ConnectionInfo(
            websocket=websocket,
            project_id=project_id,
            state=ConnectionState.CONNECTED,
            connected_at=datetime.now(),
            last_heartbeat=datetime.now()
        )

        self.active_connections[conn_id] = conn_info
        print(f"[WebSocket] 新连接建立: {conn_id} (项目: {project_id})")

        # 发送连接成功消息
        await websocket.send_json({
            "type": "connected",
            "connection_id": conn_id,
            "timestamp": datetime.now().isoformat()
        })

        return conn_id

    async def disconnect(self, conn_id: str):
        """断开连接"""
        await self._cleanup_connection(conn_id)

    def get_connection_state(self, conn_id: str) -> Optional[ConnectionState]:
        """获取连接状态"""
        conn_info = self.active_connections.get(conn_id)
        return conn_info.state if conn_info else None

    def get_project_connections(self, project_id: str) -> list:
        """获取项目的所有连接"""
        return [
            (conn_id, conn_info)
            for conn_id, conn_info in self.active_connections.items()
            if conn_info.project_id == project_id
        ]

    async def broadcast_to_project(self, project_id: str, message: dict):
        """向指定项目的所有连接广播消息"""
        project_conns = self.get_project_connections(project_id)

        if not project_conns:
            print(f"[WebSocket] 项目 {project_id} 没有活动连接")
            return

        dead_connections = []
        success_count = 0

        for conn_id, conn_info in project_conns:
            try:
                await conn_info.websocket.send_json(message)
                conn_info.message_count += 1
                conn_info.last_heartbeat = datetime.now()
                success_count += 1
            except Exception as e:
                print(f"[WebSocket] 向连接 {conn_id} 发送消息失败: {e}")
                conn_info.error_count += 1
                dead_connections.append(conn_id)

        # 清理断开的连接
        for conn_id in dead_connections:
            await self._cleanup_connection(conn_id)

        if dead_connections:
            print(f"[WebSocket] 已移除 {len(dead_connections)} 个断开的连接")

        return success_count

    async def broadcast(self, message: dict):
        """广播消息到所有连接（带错误处理和重试）"""
        dead_connections = []
        success_count = 0

        for conn_id, conn_info in self.active_connections.items():
            try:
                # 单次发送失败不重试，避免阻塞其他连接
                await conn_info.websocket.send_json(message)
                conn_info.message_count += 1
                conn_info.last_heartbeat = datetime.now()
                success_count += 1
            except Exception as e:
                print(f"[WebSocket] 向连接 {conn_id} 发送消息失败: {e}")
                conn_info.error_count += 1
                dead_connections.append(conn_id)

        # 清理断开的连接
        for conn_id in dead_connections:
            await self._cleanup_connection(conn_id)

        if dead_connections:
            print(f"[WebSocket] 已移除 {len(dead_connections)} 个断开的连接")

        return success_count

    def get_connection_info(self, conn_id: str) -> Optional[ConnectionInfo]:
        """获取连接信息"""
        return self.active_connections.get(conn_id)

    def get_all_connections(self) -> Dict[str, ConnectionInfo]:
        """获取所有连接"""
        return self.active_connections.copy()

    def get_connection_count(self) -> int:
        """获取连接数量"""
        return len(self.active_connections)


# 创建全局连接管理器实例
manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, project_id: str, token: str = None):
    """WebSocket 端点"""
    conn_id = await manager.connect(websocket, project_id)

    try:
        while True:
            # 接收消息
            data = await websocket.receive_json()

            # 更新心跳时间
            conn_info = manager.get_connection_info(conn_id)
            if conn_info:
                conn_info.last_heartbeat = datetime.now()

            # 处理不同类型的消息
            message_type = data.get("type")

            if message_type == "heartbeat":
                # 心跳响应
                await websocket.send_json({
                    "type": "heartbeat_ack",
                    "timestamp": datetime.now().isoformat()
                })
            elif message_type == "message":
                # 普通消息，广播给项目中的其他连接
                await manager.broadcast_to_project(project_id, {
                    "type": "message",
                    "from": conn_id,
                    "content": data.get("content"),
                    "timestamp": datetime.now().isoformat()
                })
            # 可以添加更多消息类型的处理

    except WebSocketDisconnect:
        print(f"[WebSocket] 连接 {conn_id} 断开")
        await manager.disconnect(conn_id)
    except Exception as e:
        print(f"[WebSocket] 连接 {conn_id} 发生错误: {e}")
        await manager.disconnect(conn_id)
