"""WebSocket 连接管理"""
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
        """检查所有连接的心跳"""
        now = datetime.now()
        dead_connections = []
        
        for conn_id, conn_info in self.active_connections.items():
            time_since_heartbeat = (now - conn_info.last_heartbeat).total_seconds()
            
            if time_since_heartbeat > self.heartbeat_interval * self.max_heartbeat_misses:
                print(f"[WebSocket] 连接 {conn_id} 心跳超时，标记为断开")
                dead_connections.append(conn_id)
            else:
                # 发送心跳请求
                try:
                    await conn_info.websocket.send_json({
                        "type": "heartbeat",
                        "timestamp": now.isoformat()
                    })
                except Exception as e:
                    print(f"[WebSocket] 发送心跳失败: {e}")
                    dead_connections.append(conn_id)
        
        # 移除断开的连接
        for conn_id in dead_connections:
            await self._cleanup_connection(conn_id)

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
                print(f"[WebSocket] 发送消息失败，标记连接为断开: {e}")
                conn_info.error_count += 1
                dead_connections.append(conn_id)

        # 移除断开的连接
        for conn_id in dead_connections:
            await self._cleanup_connection(conn_id)

        if dead_connections:
            print(f"[WebSocket] 已移除 {len(dead_connections)} 个断开的连接")
        
        return success_count

    async def send_to_connection(self, conn_id: str, message: dict) -> bool:
        """向指定连接发送消息"""
        conn_info = self.active_connections.get(conn_id)
        if not conn_info:
            return False
        
        try:
            await conn_info.websocket.send_json(message)
            conn_info.message_count += 1
            conn_info.last_heartbeat = datetime.now()
            return True
        except Exception as e:
            print(f"[WebSocket] 向连接 {conn_id} 发送消息失败: {e}")
            conn_info.error_count += 1
            await self._cleanup_connection(conn_id)
            return False

    def get_connection_stats(self) -> dict:
        """获取连接统计信息"""
        total_connections = len(self.active_connections)
        total_messages = sum(conn.message_count for conn in self.active_connections.values())
        total_errors = sum(conn.error_count for conn in self.active_connections.values())
        
        return {
            "total_connections": total_connections,
            "total_messages": total_messages,
            "total_errors": total_errors,
            "connections_by_state": {
                state.value: sum(
                    1 for conn in self.active_connections.values()
                    if conn.state == state
                )
                for state in ConnectionState
            }
        }


def get_manager():
    """获取连接管理器单例"""
    global manager_instance
    if manager_instance is None:
        manager_instance = ConnectionManager()
    return manager_instance


def set_globals(projects_dict, db_instance, llm_client, default_output_dir):
    """设置全局变量"""
    globals().update({
        'projects': projects_dict,
        'db': db_instance,
        'llm_client': llm_client,
        'DEFAULT_OUTPUT_DIR': default_output_dir
    })


async def websocket_endpoint(websocket: WebSocket, project_id: str, token: str = None):
    """WebSocket 连接用于实时更新

    安全认证机制：
    1. 连接后客户端立即发送认证消息（推荐，最安全）
    2. Token 通过 WebSocket 子协议传递
    3. 从 Cookie 获取 token（FastAPI WebSocket 支持）
    4. 查询参数传递（仅开发环境，存在风险）

    Args:
        websocket: WebSocket 连接对象
        project_id: 项目 ID
        token: 认证令牌（可选，优先使用连接后的认证消息）
    """
    global projects, db, llm_client, DEFAULT_OUTPUT_DIR

    from logger_config import logger
    from auth.security import decode_access_token

    logger.info(f"[DEBUG] WebSocket connection attempt, project_id: {project_id}")

    manager = get_manager()

    # 先接受连接，等待认证消息
    conn_id = await manager.connect(websocket, project_id)

    # 等待第一条消息（必须是认证消息）
    auth_message = None
    auth_verified = False

    try:
        # 设置超时，等待认证消息（5秒）
        auth_message = await asyncio.wait_for(websocket.receive_json(), timeout=5.0)
        logger.info(f"[DEBUG] Received first message: {auth_message.get('type', 'unknown')}")

        # 检查是否是认证消息
        if auth_message and auth_message.get('type') == 'auth':
            auth_token = auth_message.get('token')
            if not auth_token:
                raise ValueError("No token in auth message")

            logger.info(f"[SECURITY] Token from auth message")

            # 验证 token
            payload = decode_access_token(auth_token)
            if not payload:
                logger.warning(f"[SECURITY] Invalid token in auth message, project_id: {project_id}")
                await websocket.close(code=1008, reason="Invalid token")
                await manager.disconnect(conn_id)
                return

            logger.info(f"[SECURITY] WebSocket authenticated, user: {payload.get('username', 'unknown')}")
            auth_verified = True

            # 发送认证成功消息
            await websocket.send_json({
                "type": "auth_success",
                "connection_id": conn_id,
                "timestamp": datetime.now().isoformat()
            })
        else:
            # 收到非认证消息，拒绝连接
            logger.warning(f"[SECURITY] First message is not auth, type: {auth_message.get('type')}")
            await websocket.close(code=1008, reason="Authentication required")
            await manager.disconnect(conn_id)
            return

    except asyncio.TimeoutError:
        logger.warning(f"[SECURITY] No auth message received within timeout, project_id: {project_id}")
        await websocket.close(code=1008, reason="Authentication timeout")
        await manager.disconnect(conn_id)
        return
    except ValueError as e:
        logger.error(f"[SECURITY] Auth error: {e}")
        await websocket.close(code=1008, reason="Authentication failed")
        await manager.disconnect(conn_id)
        return
    except Exception as e:
        logger.error(f"[SECURITY] Auth message error: {e}")
        await websocket.close(code=1008, reason="Authentication failed")
        await manager.disconnect(conn_id)
        return

    # 认证失败，断开连接
    if not auth_verified:
        await websocket.close(code=1008, reason="Authentication failed")
        await manager.disconnect(conn_id)
        return

    # 设置重试回调，用于发送WebSocket消息
    async def retry_broadcast(message):
        """重试消息广播"""
        await manager.broadcast({
            "project_id": project_id,
            **message
        })

    set_retry_callback(retry_broadcast)

    try:
        logger.info(f"[DEBUG] Projects in memory: {list(projects.keys())}")
        logger.info(f"[DEBUG] Project exists: {project_id in projects}")
        if project_id not in projects:
            logger.error(f"[DEBUG] Project not found: {project_id}")
            await manager.broadcast_to_project(project_id, {
                "error": "项目不存在"
            })
            await manager.disconnect(conn_id)
            return

        # 创建 Agents
        from agents import ProductManagerV2, ArchitectV2, EngineerV2, ProjectManagerV2, CodeReviewerV2
        from agents.agent_registry import AgentRegistry
        agents = [
            ProductManagerV2("张明"),
            ArchitectV2("李华"),
            EngineerV2("王伟"),
            ProjectManagerV2("刘芳"),
            CodeReviewerV2("赵敏")
        ]

        # 创建Agent注册表
        registry = AgentRegistry()

        # 为每个Agent设置数据库连接、项目ID和注册表
        for agent in agents:
            agent.set_database(db)
            agent.set_project_id(project_id)
            agent.set_registry(registry)
            agent.register_self()
            # 启动消息处理
            asyncio.create_task(agent.process_messages())

        # 启动定期协商会议并跟踪任务
        meeting_task = asyncio.create_task(_schedule_periodic_meetings(agents, project_id, manager))
        project_tasks[project_id] = [meeting_task]

        await manager.broadcast_to_project(project_id, {
            "type": "info",
            "message": f"🤖 正在使用 {llm_client.config.model} 生成内容..."
        })
        logger.info("[DEBUG] 发送了 LLM 模型信息消息")

        from routes.models import AgentStatus
        projects[project_id].agents = [
            AgentStatus(name=agent.name, role=agent.role, status="idle", progress=0.0)
            for agent in agents
        ]
        projects[project_id].status = "processing"



        # 创建任务（仅当任务不存在时）
        existing_tasks = await db.list_tasks(project_id)
        if not existing_tasks:
            for agent in agents:
                await db.create_task(
                    project_id=project_id,
                    name=agent.role,
                    agent_name=agent.name,
                    agent_role=agent.role,
                    status="idle"
                )

        await manager.broadcast_to_project(project_id, {
            "type": "project_started",
            "agents": [{"name": agent.name, "role": agent.role} for agent in agents]
        })

        # 创建项目执行任务包装器
        async def project_execution_wrapper():
            """项目执行包装器，用于注册到 project_tasks 以便取消"""
            try:
                await _execute_agents_workflow(agents, project_id, manager, update_callback)
            except asyncio.CancelledError:
                logger.info(f"项目 {project_id} 执行已被取消")
                raise
            except Exception as e:
                logger.error(f"项目 {project_id} 执行异常: {e}")
                await manager.broadcast_to_project(project_id, {
                    "type": "error",
                    "message": f"项目执行异常: {str(e)}"
                })
            finally:
                # 完成后从任务列表中移除执行任务
                if project_id in project_tasks:
                    task_list = project_tasks[project_id]
                    # 保留 meeting_task，只移除执行任务
                    project_tasks[project_id] = [t for t in task_list if t != execution_task]
                    if not project_tasks[project_id]:
                        del project_tasks[project_id]

        # 启动项目执行任务
        execution_task = asyncio.create_task(project_execution_wrapper())
        # 将执行任务添加到 project_tasks
        if project_id not in project_tasks:
            project_tasks[project_id] = []
        project_tasks[project_id].append(execution_task)
        logger.info(f"已为项目 {project_id} 注册执行任务")

        async def update_callback(message):
            """更新回调函数"""
            try:
                await manager.broadcast_to_project(project_id, message)

                # 根据消息类型记录到数据库
                msg_type = message.get("type")

                if msg_type == "agent_update":
                    # agent_update 消息不记录到日志，因为它们只是状态更新
                    pass
                elif msg_type in ["info", "error", "file_generated", "retry_attempt", "retry_failed", "generation_failed"]:
                    # 对于这些消息类型，记录 message 字段
                    msg_text = message.get("message", "")
                    log_level = "error" if msg_type in ["error", "generation_failed"] else "info"
                    if msg_text:  # 只记录非空消息
                        await db.create_log(
                            project_id=project_id,
                            level=log_level,
                            message=msg_text
                        )
            except Exception as e:
                # 使用错误处理器处理回调中的异常
                error_dict = ErrorHandler.handle_exception(
                    e,
                    context={
                        "project_id": project_id,
                        "operation": "update_callback",
                        "message": message
                    }
                )
                logger.error(f"[ERROR] 更新回调失败: {error_dict}")

        # Agent 协作 - 等待异步任务执行完成
        await execution_task


    except asyncio.CancelledError:
        # 项目被取消,不记录为错误
        logger.info(f"项目 {project_id} 的 WebSocket 连接已被取消")
        await manager.disconnect(conn_id)
    except WebSocketDisconnect:
        await manager.disconnect(conn_id)
        if project_id in projects:
            await db.update_project_status(project_id, "error")
            logger.info(f"[DEBUG] WebSocket 连接断开: {project_id}")
    except Exception as e:
        # 使用错误处理器处理异常
        error_dict = ErrorHandler.handle_exception(
            e,
            context={
                "project_id": project_id,
                "connection_id": conn_id,
                "operation": "websocket_endpoint"
            }
        )
        
        logger.error(f"[ERROR] 项目执行出错: {project_id}")
        logger.error(f"[ERROR] 错误详情: {error_dict}")

        await manager.broadcast_to_project(project_id, {
            "type": "error",
            "error": error_dict
        })

        await manager.disconnect(conn_id)
        if project_id in projects:
            await db.update_project_status(project_id, "error")
            await db.create_log(
                project_id=project_id,
                level="error",
                message=f"项目执行出错: {error_dict.get('message', '未知错误')}"
            )


async def _schedule_periodic_meetings(agents, project_id, manager):
    """定期调度检查点会议（优化版：阶段跟踪+缓存+补开机制）"""
    meeting_interval = 180  # 3分钟间隔
    meeting_count = 0
    # 去除次数限制，改用阶段跟踪

    # 会议阶段记录（每个阶段标记是否已召开）
    phase_to_meetings = {"requirement": False, "architecture": False, "development": False, "testing": False}

    while True:
        await asyncio.sleep(meeting_interval)

        try:
            all_completed = all(agent.status == "completed" for agent in agents)
            if all_completed:
                # 所有Agent完成，召开最终复盘会议
                await _hold_final_checkpoint_meeting(agents, project_id, manager)
                break

            # 紧急错误处理：优先级最高（跳过间隔检查）
            error_agents = [agent.name for agent in agents if agent.status == "error"]
            if error_agents:
                await _hold_checkpoint_meeting(
                    agents=agents,
                    project_id=project_id,
                    manager=manager,
                    meeting_type="emergency",
                    topic="紧急检查点：处理Agent错误"
                )
                continue

            # 确定项目阶段和会议类型
            project_phase = _determine_project_phase(agents)

            # 根据阶段决定是否召开会议
            should_hold = False
            meeting_type = "sync"

            if project_phase == "requirement" and not phase_to_meetings["requirement"]:
                should_hold = True
                meeting_type = "requirement_review"
                phase_to_meetings["requirement"] = True
            elif project_phase == "architecture" and not phase_to_meetings["architecture"]:
                should_hold = True
                meeting_type = "architecture_review"
                phase_to_meetings["architecture"] = True
            elif project_phase == "development" and not phase_to_meetings["development"]:
                should_hold = True
                meeting_type = "development_sync"
                phase_to_meetings["development"] = True
            elif project_phase == "testing" and not phase_to_meetings["testing"]:
                should_hold = True
                meeting_type = "testing_review"
                phase_to_meetings["testing"] = True

            if should_hold:
                meeting_id = await _hold_checkpoint_meeting(
                    agents=agents,
                    project_id=project_id,
                    manager=manager,
                    meeting_type=meeting_type,
                    topic=f"检查点会议 - {project_phase.upper()}阶段"
                )

                if meeting_id:
                    meeting_count += 1
                    print(f"[Checkpoint] 已召开第{meeting_count}次检查点会议: {meeting_type}")

        except Exception as e:
            error_dict = ErrorHandler.handle_exception(
                e,
                context={"project_id": project_id, "operation": "schedule_periodic_meetings"}
            )
            logger.error(f"[ERROR] 检查点会议调度失败: {error_dict}")


async def _hold_checkpoint_meeting(agents, project_id, manager, meeting_type, topic):
    """召开合并的检查点会议（状态同步+评审+复盘）"""
    meeting_manager = get_meeting_manager()

    # 根据会议类型构建议程
    agenda_map = {
        "emergency": [AgendaItem.CONFLICT_RESOLUTION, AgendaItem.STATUS_SYNC],
        "requirement_review": [AgendaItem.STATUS_SYNC, AgendaItem.DECISION_MAKING],
        "architecture_review": [AgendaItem.STATUS_SYNC, AgendaItem.DECISION_MAKING],
        "development_sync": [AgendaItem.STATUS_SYNC, AgendaItem.EXPERIENCE_SHARING],
        "testing_review": [AgendaItem.STATUS_SYNC, AgendaItem.DECISION_MAKING],
        "final": [AgendaItem.STATUS_SYNC, AgendaItem.EXPERIENCE_SHARING, AgendaItem.DECISION_MAKING]
    }

    agenda = agenda_map.get(meeting_type, [AgendaItem.STATUS_SYNC])

    # 检查会议间隔（紧急会议跳过检查）
    skip_interval = meeting_type == "emergency"

    meeting_id = meeting_manager.schedule_meeting(
        topic=topic,
        participants=[agent.name for agent in agents],
        agenda=agenda,
        delay_seconds=0,
        skip_interval_check=skip_interval,
        meeting_type="checkpoint"
    )

    if not meeting_id:
        print(f"[DEBUG] 检查点会议被跳过: {topic}")
        return None

    print(f"[Checkpoint] 召开检查点会议: {topic}")
    await manager.broadcast_to_project(project_id, {
        "type": "meeting_started",
        "meeting_id": meeting_id,
        "topic": topic,
        "agenda": [item.value for item in agenda]
    })

    # Agent加入会议
    for agent in agents:
        if hasattr(agent, 'join_meeting'):
            await agent.join_meeting(meeting_id)

    # 执行议程
    for agenda_item in agenda:
        await _process_agenda_item(agents, meeting_id, agenda_item, project_id, manager, meeting_type)

    # 完成会议
    summary = await _generate_meeting_summary(agents, meeting_type)
    await meeting_manager.complete_meeting(meeting_id, summary, {agent.name: agent for agent in agents})

    # 清理会议缓存
    clear_meeting_cache(meeting_id)

    return meeting_id


async def _hold_final_checkpoint_meeting(agents, project_id, manager):
    """召开最终检查点会议（项目复盘+补开遗漏会议）"""
    # 先检查并补开遗漏的会议
    await _makeup_missing_meetings(agents, project_id, manager)

    # 再召开最终复盘会议
    meeting_id = await _hold_checkpoint_meeting(agents, project_id, manager, "final", "项目最终复盘会议")

    # 记录会议完成的审计日志
    if meeting_id:
        await db.create_audit_log(
            user_id=None,
            action="meeting_complete",
            resource_type="meeting",
            resource_id=meeting_id,
            details=json.dumps({
                "project_id": project_id,
                "topic": "项目最终复盘会议",
                "summary": "项目已完成"
            }),
            status="success"
        )

        await manager.broadcast_to_project(project_id, {
            "type": "meeting_completed",
            "meeting_id": meeting_id,
            "summary": "项目已完成"
        })


async def _makeup_missing_meetings(agents, project_id, manager):
    """补开遗漏的会议（项目结束前检查）"""
    meeting_manager = get_meeting_manager()

    # 获取所有已召开的检查点会议
    history = meeting_manager.get_meeting_history(limit=100)
    checkpoint_meetings = [
        m for m in history
        if "checkpoint" in m.meeting_id.lower()
    ]

    # 检查各阶段是否已召开会议
    phase_meetings_held = set()
    for meeting in checkpoint_meetings:
        if "requirement" in meeting.topic.lower():
            phase_meetings_held.add("requirement")
        elif "architecture" in meeting.topic.lower():
            phase_meetings_held.add("architecture")
        elif "development" in meeting.topic.lower():
            phase_meetings_held.add("development")
        elif "testing" in meeting.topic.lower():
            phase_meetings_held.add("testing")

    # 定义需要召开的会议
    required_meetings = {
        "requirement": ("requirement_review", "补开会议 - 需求确认阶段"),
        "architecture": ("architecture_review", "补开会议 - 架构设计阶段"),
        "development": ("development_sync", "补开会议 - 开发同步阶段"),
        "testing": ("testing_review", "补开会议 - 测试评审阶段")
    }

    # 补开遗漏的会议
    makeup_count = 0
    for phase, (meeting_type, topic) in required_meetings.items():
        if phase not in phase_meetings_held:
            print(f"[Makeup] 检测到遗漏的{phase}阶段会议，正在补开...")
            meeting_id = await _hold_checkpoint_meeting(
                agents=agents,
                project_id=project_id,
                manager=manager,
                meeting_type=meeting_type,
                topic=topic
            )
            if meeting_id:
                makeup_count += 1
                print(f"[Makeup] 已补开{phase}阶段会议")

    if makeup_count > 0:
        print(f"[Makeup] 共补开 {makeup_count} 个遗漏的会议")
    else:
        print(f"[Makeup] 所有阶段的检查点会议已召开，无需补开")


async def _process_agenda_item(agents, meeting_id, agenda_item, project_id, manager, meeting_type="sync"):
    """处理会议议程项（增强版：支持不同会议类型）"""
    meeting_manager = get_meeting_manager()

    if agenda_item == AgendaItem.STATUS_SYNC:
        await manager.broadcast_to_project(project_id, {
            "type": "meeting_agenda",
            "agenda_item": "status_sync",
            "message": "正在同步各Agent状态..."
        })

        # 使用缓存避免重复生成
        status_summary = await _get_cached_status_summary(agents, meeting_id)
        if status_summary:
            await meeting_manager.add_note(meeting_id, status_summary, "System")

        # Agent同步状态（轻量级，不生成新内容）
        for agent in agents:
            if hasattr(agent, 'sync_meeting_status'):
                await agent.sync_meeting_status(meeting_id)

    elif agenda_item == AgendaItem.CONFLICT_RESOLUTION:
        await manager.broadcast_to_project(project_id, {
            "type": "meeting_agenda",
            "agenda_item": "conflict_resolution",
            "message": "正在检查并解决冲突..."
        })

        meeting = meeting_manager.get_meeting(meeting_id)
        if meeting and meeting.conflicts:
            for conflict in meeting.conflicts:
                await manager.broadcast_to_project(project_id, {
                    "type": "conflict_detected",
                    "conflict": conflict
                })

    elif agenda_item == AgendaItem.DECISION_MAKING:
        # 根据会议类型执行不同的决策逻辑
        if meeting_type in ["requirement_review", "architecture_review"]:
            await _conduct_review(agents, meeting_id, meeting_type, project_id, manager)
        elif meeting_type == "final":
            await _conduct_final_review(agents, meeting_id, project_id, manager)
        else:
            await manager.broadcast_to_project(project_id, {
                "type": "meeting_agenda",
                "agenda_item": "decision_making",
                "message": "正在制定决策..."
            })

            for agent in agents:
                if hasattr(agent, 'propose_decision') and agent.status == "working":
                    await agent.propose_decision(
                        meeting_id=meeting_id,
                        decision_type="task_progress",
                        description=f"{agent.name}当前任务: {agent.current_task}"
                    )

    elif agenda_item == AgendaItem.EXPERIENCE_SHARING:
        await manager.broadcast_to_project(project_id, {
            "type": "meeting_agenda",
            "agenda_item": "experience_sharing",
            "message": "正在分享经验..."
        })

        for agent in agents:
            if hasattr(agent, 'reflect'):
                try:
                    reflection = await agent.reflect(project_id)
                    if reflection and reflection.get("summary"):
                        await meeting_manager.add_note(meeting_id, f"[{agent.name}] {reflection['summary']}", agent.name)
                        await manager.broadcast_to_project(project_id, {
                            "type": "experience_shared",
                            "agent_name": agent.name,
                            "experience": reflection["summary"]
                        })
                except Exception as e:
                    print(f"[Warning] Agent {agent.name} 反思失败: {e}")


async def _conduct_review(agents, meeting_id, review_type, project_id, manager):
    """执行评审（在决策制定议程中）"""
    meeting_manager = get_meeting_manager()

    await manager.broadcast_to_project(project_id, {
        "type": "meeting_agenda",
        "agenda_item": "review",
        "message": f"正在执行{review_type}评审..."
    })

    # 获取相关Agent的产出
    review_results = []
    for agent in agents:
        if hasattr(agent, 'get_artifacts'):
            try:
                # 使用缓存避免重复获取
                artifacts = await _get_cached_artifacts(agent, meeting_id)
                if artifacts:
                    review_results.append({
                        "agent": agent.name,
                        "artifacts": artifacts
                    })
            except Exception as e:
                print(f"[Warning] 获取{agent.name}产出失败: {e}")

    # 记录评审结果
    if review_results:
        await meeting_manager.make_decision(
            meeting_id=meeting_id,
            decision_type="review_result",
            description=f"评审完成: {len(review_results)}个Agent提交了产出",
            proposed_by="System"
        )


async def _conduct_final_review(agents, meeting_id, project_id, manager):
    """执行最终复盘（在项目结束时）"""
    meeting_manager = get_meeting_manager()

    await manager.broadcast_to_project(project_id, {
        "type": "meeting_agenda",
        "agenda_item": "final_review",
        "message": "正在执行项目复盘..."
    })

    # 收集项目指标
    completed_agents = sum(1 for a in agents if a.status == "completed")
    total_tasks = sum(len(getattr(a, 'completed_tasks', [])) for a in agents if hasattr(a, 'completed_tasks'))

    await meeting_manager.add_note(
        meeting_id,
        f"项目完成率: {completed_agents}/{len(agents)} | 完成任务数: {total_tasks}",
        "System"
    )

    # 提取学习内容
    for agent in agents:
        if hasattr(agent, 'learnings') and agent.learnings:
            await meeting_manager.add_note(
                meeting_id,
                f"[{agent.name}] 学习要点: {len(agent.learnings)}条",
                "System"
            )


def _determine_project_phase(agents):
    """根据 Agent 状态判断项目阶段"""
    product_manager = next((a for a in agents if a.role == "产品经理"), None)
    architect = next((a for a in agents if a.role == "架构师"), None)
    engineer = next((a for a in agents if a.role == "工程师"), None)

    all_completed = all(a.status == "completed" for a in agents)

    if all_completed:
        return "testing"
    elif product_manager and product_manager.status != "completed":
        return "requirement"
    elif architect and architect.status != "completed":
        return "architecture"
    elif engineer and engineer.status != "completed":
        return "development"
    else:
        return "testing"


# 缓存相关变量和函数
_status_summary_cache = {}
_artifacts_cache = {}
CACHE_TTL = 120  # 缓存有效期2分钟


async def _get_cached_status_summary(agents, meeting_id):
    """获取缓存的状态汇总"""
    cache_key = f"{meeting_id}_status"
    current_time = datetime.now().timestamp()

    if cache_key in _status_summary_cache:
        cached_data = _status_summary_cache[cache_key]
        if current_time - cached_data["timestamp"] < CACHE_TTL:
            print(f"[Cache] 使用缓存的状态汇总")
            return cached_data["summary"]

    # 生成新的状态汇总
    summary = await _generate_status_summary(agents)
    _status_summary_cache[cache_key] = {
        "summary": summary,
        "timestamp": current_time
    }
    return summary


async def _get_cached_artifacts(agent, meeting_id):
    """获取缓存的Agent产出"""
    cache_key = f"{meeting_id}_{agent.name}_artifacts"
    current_time = datetime.now().timestamp()

    if cache_key in _artifacts_cache:
        cached_data = _artifacts_cache[cache_key]
        if current_time - cached_data["timestamp"] < CACHE_TTL:
            print(f"[Cache] 使用缓存的{agent.name}产出")
            return cached_data["artifacts"]

    # 获取新的产出
    artifacts = await agent.get_artifacts()
    if artifacts:
        _artifacts_cache[cache_key] = {
            "artifacts": artifacts,
            "timestamp": current_time
        }
    return artifacts


def clear_meeting_cache(meeting_id):
    """清理会议相关缓存"""
    keys_to_delete = [k for k in _status_summary_cache.keys() if meeting_id in k]
    keys_to_delete.extend([k for k in _artifacts_cache.keys() if meeting_id in k])

    for key in keys_to_delete:
        if key in _status_summary_cache:
            del _status_summary_cache[key]
        if key in _artifacts_cache:
            del _artifacts_cache[key]

    print(f"[Cache] 已清理会议 {meeting_id} 的缓存")


async def _generate_status_summary(agents):
    """生成状态汇总"""
    lines = ["📊 状态汇总", ""]

    for agent in agents:
        status_icon = {"completed": "✅", "working": "🔄", "idle": "⏸️", "error": "❌"}.get(agent.status, "❓")
        progress = int(getattr(agent, 'progress', 0) * 100)
        current_task = getattr(agent, 'current_task', '无')

        lines.append(f"{status_icon} {agent.name}: {agent.status}")
        lines.append(f"   进度: {progress}%")
        lines.append(f"   当前任务: {current_task}")
        lines.append("")

    return "\n".join(lines)


async def _generate_meeting_summary(agents, meeting_type):
    """生成会议总结"""
    summaries = {
        "emergency": "已处理Agent错误并解决冲突",
        "requirement_review": "需求已确认并对齐",
        "architecture_review": "技术架构已评审通过",
        "development_sync": "开发进度已同步",
        "testing_review": "测试结果已评审",
        "final": await _generate_final_summary(agents)
    }

    return summaries.get(meeting_type, "检查点会议已完成")


async def _generate_final_summary(agents):
    """生成最终总结"""
    completed = sum(1 for a in agents if a.status == "completed")
    total = len(agents)
    return f"项目完成: {completed}/{total}个Agent"
    architect = next((a for a in agents if a.role == "架构师"), None)
    engineer = next((a for a in agents if a.role == "工程师"), None)

    if product_manager and product_manager.status != "completed":
        return "requirement"
    elif architect and architect.status != "completed":
        return "architecture"
    elif engineer and engineer.status != "completed":
        return "development"
    else:
        return "review"


async def _generate_meeting_summary(agents, meeting_id, project_id, manager):
    """生成会议汇总"""
    # 统计各 Agent 的完成情况
    completed_agents = [a.name for a in agents if a.status == "completed"]
    working_agents = [a.name for a in agents if a.status == "working"]

    summary_parts = []
    if completed_agents:
        summary_parts.append(f"已完成: {', '.join(completed_agents)}")
    if working_agents:
        summary_parts.append(f"进行中: {', '.join(working_agents)}")

    summary = " | ".join(summary_parts) if summary_parts else "会议进行中"

    await manager.broadcast_to_project(project_id, {
        "type": "meeting_summary",
        "meeting_id": meeting_id,
        "summary": summary
    })


async def _execute_agents_workflow(agents, project_id, manager, update_callback):
    """执行 Agent 工作流程（可被取消）"""
    global projects, db, DEFAULT_OUTPUT_DIR

    # Agent 协作
    for agent in agents:
        logger.info(f"[DEBUG] 开始执行 Agent: {agent.name} ({agent.role})")
        tasks = await db.list_tasks(project_id)
        task = next((t for t in tasks if t["agent_name"] == agent.name), None)

        # 发送Agent开始执行的详细日志
        await manager.broadcast_to_project(project_id, {
            "type": "info",
            "message": f"🤖 {agent.name} ({agent.role}) 开始执行任务..."
        })

        # 加载该Agent的历史记忆
        await agent.load_memories(project_id)

        # 应用已学经验
        learnings = await agent.apply_learnings(projects[project_id].requirement, project_id)
        if learnings:
            await manager.broadcast_to_project(project_id, {
                "type": "info",
                "message": f"🧠 {agent.name} 应用 {len(learnings)} 条历史经验"
            })

        # 记录Agent开始执行的审计日志
        await db.create_audit_log(
            user_id=None,
            action="agent_start",
            resource_type="agent",
            resource_id=agent.name,
            details=json.dumps({
                "project_id": project_id,
                "role": agent.role,
                "requirement": projects[project_id].requirement[:100]
            }),
            status="success"
        )

        await agent.work(projects[project_id].requirement, update_callback)
        logger.info(f"[DEBUG] Agent {agent.name} ({agent.role}) 执行完成")

        # 保存Agent生成的内容到缓存
        from cache import cache_requirement_result

        # 获取Agent生成的文档和代码
        if hasattr(agent, 'generated_content') and agent.generated_content:
            for content_type, content in agent.generated_content.items():
                cache_key = f"{project_id}_{agent.role}_{content_type}"
                cache_requirement_result(
                    requirement=cache_key,
                    result=content,
                    metadata={
                        "type": content_type,
                        "project_id": project_id,
                        "agent": agent.name,
                        "agent_role": agent.role,
                        "requirement": projects[project_id].requirement
                    }
                )
                logger.info(f"[DEBUG] 已保存缓存: {cache_key}")

        # 记录Agent完成的审计日志
        await db.create_audit_log(
            user_id=None,
            action="agent_complete",
            resource_type="agent",
            resource_id=agent.name,
            details=json.dumps({
                "project_id": project_id,
                "role": agent.role,
                "task": agent.current_task,
                "progress": agent.progress
            }),
            status="success"
        )

        # 保存Agent的记忆
        await agent.save_memories(project_id)

        # 反思学习
        reflection = await agent.reflect(project_id)
        if reflection.get("summary"):
            await manager.broadcast_to_project(project_id, {
                "type": "info",
                "message": f"💡 {agent.name} 完成反思: {reflection['summary']}"
            })

        # 发送Agent完成执行的详细日志
        await manager.broadcast_to_project(project_id, {
            "type": "info",
            "message": f"✅ {agent.name} ({agent.role}) 任务完成"
        })

        for ag in projects[project_id].agents:
            if ag.name == agent.name:
                ag.status = agent.status
                ag.current_task = agent.current_task
                ag.progress = agent.progress
                break

        if task:
            await db.update_task_status(
                task_id=task["id"],
                status=agent.status,
                current_task=agent.current_task,
                progress=agent.progress
            )

    # 计算项目总体进度（所有代理进度的平均值）
    project = projects.get(project_id)
    active_agents = project.agents if project else []
    if active_agents:
        total_progress = sum(ag.progress for ag in active_agents if ag.progress is not None)
        avg_progress = total_progress / len(active_agents)
    else:
        avg_progress = 0.0

    await db.update_project_status(project_id, "processing", progress=avg_progress)

    # 使用重试管理器生成项目文档（逐个生成并实时保存）
    from retry_manager import generate_project_artifacts
    await generate_project_artifacts(
        project_id=project_id,
        projects=projects,
        db=db,
        manager=manager,
        DEFAULT_OUTPUT_DIR=DEFAULT_OUTPUT_DIR,
        skip_existing=False
    )

    # 更新项目状态为完成
    projects[project_id].status = "completed"
    projects[project_id].completed_at = datetime.now().isoformat()
    # 获取项目输出路径
    output_dir = getattr(projects[project_id], 'output_dir', DEFAULT_OUTPUT_DIR)
    project_dir = Path(output_dir) / project_id
    projects[project_id].output_path = str(project_dir)

    await db.update_project_status(
        project_id=project_id,
        status="completed",
        progress=1.0,
        completed_at=datetime.now().isoformat()
    )

    tasks = await db.list_tasks(project_id)
    artifacts = []
    if project_dir.exists():
        for file_path in project_dir.rglob("*"):
            if file_path.is_file():
                artifacts.append(str(file_path.relative_to(project_dir)))

    await manager.broadcast_to_project(project_id, {
        "type": "project_completed",
        "project_id": project_id,
        "output_path": str(project_dir),
        "artifacts": artifacts
    })


