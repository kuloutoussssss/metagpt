"""
多轮对话管理模块
支持用户与Agent的实时对话和迭代优化
"""
from typing import Dict, List, Optional, Callable
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import asyncio


class ConversationState(Enum):
    """对话状态"""
    IDLE = "idle"
    ACTIVE = "active"
    WAITING_FOR_USER = "waiting_for_user"
    OPTIMIZING = "optimizing"
    COMPLETED = "completed"


class MessageRole(Enum):
    """消息角色"""
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


@dataclass
class ConversationMessage:
    """对话消息"""
    role: MessageRole
    content: str
    timestamp: datetime
    agent_name: Optional[str] = None
    message_id: str = ""
    metadata: Dict = None

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "agent_name": self.agent_name,
            "message_id": self.message_id,
            "metadata": self.metadata or {}
        }


@dataclass
class ConversationSession:
    """对话会话"""
    session_id: str
    project_id: str
    user_id: str
    agent_name: str
    state: ConversationState
    messages: List[ConversationMessage]
    created_at: datetime
    updated_at: datetime
    optimization_count: int = 0
    feedback_history: List[Dict] = None

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "session_id": self.session_id,
            "project_id": self.project_id,
            "user_id": self.user_id,
            "agent_name": self.agent_name,
            "state": self.state.value,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "optimization_count": self.optimization_count,
            "feedback_history": self.feedback_history or []
        }


class ConversationManager:
    """对话管理器"""

    def __init__(self):
        self.active_sessions: Dict[str, ConversationSession] = {}
        self.session_history: List[ConversationSession] = []
        self.max_history_size = 100

    def create_session(
        self,
        project_id: str,
        user_id: str,
        agent_name: str
    ) -> str:
        """创建新对话会话"""
        session_id = f"conv_{datetime.now().timestamp()}"

        session = ConversationSession(
            session_id=session_id,
            project_id=project_id,
            user_id=user_id,
            agent_name=agent_name,
            state=ConversationState.IDLE,
            messages=[],
            created_at=datetime.now(),
            updated_at=datetime.now(),
            optimization_count=0,
            feedback_history=[]
        )

        self.active_sessions[session_id] = session
        print(f"[Conversation] 创建会话: {session_id} (Agent: {agent_name})")

        return session_id

    async def add_message(
        self,
        session_id: str,
        role: MessageRole,
        content: str,
        agent_name: Optional[str] = None,
        metadata: Dict = None
    ) -> Optional[ConversationMessage]:
        """添加消息到会话"""
        if session_id not in self.active_sessions:
            return None

        session = self.active_sessions[session_id]
        message = ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.now(),
            agent_name=agent_name,
            message_id=f"msg_{datetime.now().timestamp()}",
            metadata=metadata or {}
        )

        session.messages.append(message)
        session.updated_at = datetime.now()

        # 更新会话状态
        if role == MessageRole.USER:
            session.state = ConversationState.WAITING_FOR_USER
        elif role == MessageRole.AGENT:
            session.state = ConversationState.ACTIVE

        print(f"[Conversation] 添加消息到会话 {session_id}: {role.value}")

        return message

    async def get_conversation_context(
        self,
        session_id: str,
        max_messages: int = 10
    ) -> List[Dict]:
        """获取对话上下文"""
        if session_id not in self.active_sessions:
            return []

        session = self.active_sessions[session_id]
        recent_messages = session.messages[-max_messages:]

        return [msg.to_dict() for msg in recent_messages]

    async def optimize_response(
        self,
        session_id: str,
        feedback: str,
        optimization_callback: Optional[Callable] = None
    ) -> Optional[Dict]:
        """根据反馈优化响应"""
        if session_id not in self.active_sessions:
            return None

        session = self.active_sessions[session_id]
        session.state = ConversationState.OPTIMIZING
        session.optimization_count += 1

        # 记录反馈
        feedback_record = {
            "timestamp": datetime.now().isoformat(),
            "feedback": feedback,
            "optimization_count": session.optimization_count
        }
        session.feedback_history.append(feedback_record)

        # 获取最后一条Agent消息
        last_agent_message = None
        for msg in reversed(session.messages):
            if msg.role == MessageRole.AGENT:
                last_agent_message = msg
                break

        if not last_agent_message:
            return None

        # 构建优化提示
        optimization_prompt = self._build_optimization_prompt(
            original_response=last_agent_message.content,
            feedback=feedback,
            conversation_history=session.messages
        )

        result = {
            "session_id": session_id,
            "optimization_count": session.optimization_count,
            "original_message": last_agent_message.to_dict(),
            "feedback": feedback,
            "optimization_prompt": optimization_prompt
        }

        # 如果有回调函数，调用它
        if optimization_callback:
            await optimization_callback(result)

        session.state = ConversationState.ACTIVE
        session.updated_at = datetime.now()

        print(f"[Conversation] 优化响应: {session_id} (第{session.optimization_count}次)")

        return result

    def _build_optimization_prompt(
        self,
        original_response: str,
        feedback: str,
        conversation_history: List[ConversationMessage]
    ) -> str:
        """构建优化提示"""
        sections = [
            "### 对话历史:",
            "\n".join([
                f"{msg.role.value}: {msg.content}"
                for msg in conversation_history[-5:]
            ]),
            "\n### 原始响应:",
            original_response,
            "\n### 用户反馈:",
            feedback,
            "\n### 优化要求:",
            "根据用户反馈，优化原始响应。保持原有风格，但改进内容以满足反馈要求。"
        ]

        return "\n".join(sections)

    async def complete_session(self, session_id: str, summary: str = ""):
        """完成对话会话"""
        if session_id not in self.active_sessions:
            return False

        session = self.active_sessions[session_id]
        session.state = ConversationState.COMPLETED
        session.updated_at = datetime.now()

        # 添加总结消息
        if summary:
            await self.add_message(
                session_id=session_id,
                role=MessageRole.SYSTEM,
                content=f"会话总结: {summary}",
                metadata={"type": "summary"}
            )

        # 移动到历史记录
        self.session_history.append(session)
        del self.active_sessions[session_id]

        # 限制历史记录大小
        if len(self.session_history) > self.max_history_size:
            self.session_history = self.session_history[-self.max_history_size:]

        print(f"[Conversation] 完成会话: {session_id}")

        return True

    async def cancel_session(self, session_id: str, reason: str = ""):
        """取消对话会话"""
        if session_id not in self.active_sessions:
            return False

        session = self.active_sessions[session_id]
        session.state = ConversationState.COMPLETED
        session.updated_at = datetime.now()

        # 添加取消消息
        if reason:
            await self.add_message(
                session_id=session_id,
                role=MessageRole.SYSTEM,
                content=f"会话取消: {reason}",
                metadata={"type": "cancellation"}
            )

        # 移动到历史记录
        self.session_history.append(session)
        del self.active_sessions[session_id]

        print(f"[Conversation] 取消会话: {session_id} - {reason}")

        return True

    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """获取会话信息"""
        if session_id in self.active_sessions:
            return self.active_sessions[session_id]

        for session in self.session_history:
            if session.session_id == session_id:
                return session

        return None

    def get_active_sessions(self, user_id: Optional[str] = None) -> List[ConversationSession]:
        """获取活动会话"""
        sessions = list(self.active_sessions.values())

        if user_id:
            sessions = [s for s in sessions if s.user_id == user_id]

        return sessions

    def get_session_history(
        self,
        user_id: Optional[str] = None,
        limit: int = 10
    ) -> List[ConversationSession]:
        """获取会话历史"""
        history = self.session_history

        if user_id:
            history = [s for s in history if s.user_id == user_id]

        return history[-limit:]


# 全局对话管理器实例
conversation_manager = ConversationManager()


def get_conversation_manager() -> ConversationManager:
    """获取对话管理器实例"""
    return conversation_manager
