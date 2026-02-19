"""
Agent注册表
管理所有已注册的Agent，支持Agent间通信
"""
from typing import Dict, Optional
import asyncio


class AgentMessage:
    """Agent消息类"""

    def __init__(
        self,
        sender: str,
        receiver: str,
        message_type: str,
        content: dict,
        timestamp: float = None
    ):
        self.sender = sender
        self.receiver = receiver
        self.message_type = message_type  # request, response, event, notification
        self.content = content
        self.timestamp = timestamp or asyncio.get_event_loop().time()

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "type": self.message_type,
            "content": self.content,
            "timestamp": self.timestamp
        }


class AgentRegistry:
    """Agent注册表（单例模式）"""

    _instance = None
    _agents: Dict[str, 'BaseAgent'] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def register(self, agent: 'BaseAgent'):
        """注册Agent"""
        self._agents[agent.name] = agent
        print(f"[AgentRegistry] 注册Agent: {agent.name} ({agent.role})")

    def get_agent(self, name: str) -> Optional['BaseAgent']:
        """获取Agent"""
        return self._agents.get(name)

    def list_agents(self) -> list:
        """列出所有Agent名称"""
        return list(self._agents.keys())

    def unregister(self, name: str):
        """注销Agent"""
        if name in self._agents:
            del self._agents[name]
            print(f"[AgentRegistry] 注销Agent: {name}")

    def clear(self):
        """清空所有Agent（用于项目切换）"""
        self._agents.clear()
        print(f"[AgentRegistry] 清空所有Agent")


# 获取注册表实例的便捷函数
def get_registry() -> AgentRegistry:
    """获取Agent注册表实例"""
    return AgentRegistry()
