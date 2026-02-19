"""
集成测试
测试多个模块之间的协作
"""
import pytest
import tempfile
import os
import asyncio
from pathlib import Path

from database.database import Database
from agents.base_agent import BaseAgent
from agents.agent_registry import AgentRegistry, AgentMessage
from agents.meeting_manager import get_meeting_manager, AgendaItem
from agents.conversation_manager import get_conversation_manager, MessageRole


class MockAgent(BaseAgent):
    """模拟Agent用于测试"""

    def __init__(self, name, role):
        super().__init__(name, role)
        self.received_messages = []

    async def work(self, requirement, update_callback):
        """模拟工作"""
        await self._update_progress(update_callback, "测试任务", 1.0)
        await self._mark_completed(update_callback)

    async def handle_agent_message(self, message):
        """处理消息"""
        self.received_messages.append(message)
        await super().handle_agent_message(message)


@pytest.fixture
def temp_db():
    """创建临时数据库用于测试"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)

    db = Database(db_path=path)
    yield db

    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def agent_registry():
    """创建Agent注册表"""
    return AgentRegistry()


@pytest.fixture
def meeting_manager():
    """获取会议管理器"""
    return get_meeting_manager()


@pytest.fixture
def conversation_manager():
    """获取对话管理器"""
    return get_conversation_manager()


class TestAgentCommunication:
    """测试Agent通信"""

    @pytest.mark.asyncio
    async def test_agent_message_passing(self, agent_registry):
        """测试Agent消息传递"""
        agent1 = MockAgent("Agent1", "Role1")
        agent2 = MockAgent("Agent2", "Role2")

        agent1.set_registry(agent_registry)
        agent2.set_registry(agent_registry)

        agent1.register_self()
        agent2.register_self()

        # 发送消息
        await agent1.send_message(
            receiver_name="Agent2",
            message_type="test",
            content={"data": "test"}
        )

        # 处理消息
        await agent2.process_messages()

        assert len(agent2.received_messages) == 1
        assert agent2.received_messages[0].sender == "Agent1"

    @pytest.mark.asyncio
    async def test_agent_registry(self, agent_registry):
        """测试Agent注册表"""
        agent1 = MockAgent("Agent1", "Role1")
        agent2 = MockAgent("Agent2", "Role2")

        agent1.set_registry(agent_registry)
        agent2.set_registry(agent_registry)

        agent1.register_self()
        agent2.register_self()

        # 验证注册
        assert agent_registry.get_agent("Agent1") == agent1
        assert agent_registry.get_agent("Agent2") == agent2
        assert len(agent_registry.list_agents()) == 2


class TestMeetingIntegration:
    """测试会议集成"""

    @pytest.mark.asyncio
    async def test_meeting_creation(self, meeting_manager):
        """测试会议创建"""
        meeting_id = meeting_manager.schedule_meeting(
            topic="测试会议",
            participants=["Agent1", "Agent2"],
            agenda=[AgendaItem.STATUS_SYNC]
        )

        meeting = meeting_manager.get_meeting(meeting_id)
        assert meeting is not None
        assert meeting.topic == "测试会议"
        assert len(meeting.participants) == 2

    @pytest.mark.asyncio
    async def test_conflict_resolution(self, meeting_manager):
        """测试冲突解决"""
        meeting_id = meeting_manager.schedule_meeting(
            topic="冲突解决会议",
            participants=["Agent1", "Agent2"],
            agenda=[AgendaItem.CONFLICT_RESOLUTION]
        )

        # 报告冲突
        conflict = await meeting_manager.report_conflict(
            meeting_id=meeting_id,
            conflict_type="test_conflict",
            description="测试冲突",
            involved_agents=["Agent1", "Agent2"],
            reporter="Agent1"
        )

        assert conflict is not None
        assert conflict["type"] == "test_conflict"

        # 检查自动解决
        meeting = meeting_manager.get_meeting(meeting_id)
        assert len(meeting.decisions) > 0


class TestConversationIntegration:
    """测试对话集成"""

    @pytest.mark.asyncio
    async def test_conversation_session(self, conversation_manager):
        """测试对话会话"""
        session_id = conversation_manager.create_session(
            project_id="test_project",
            user_id="test_user",
            agent_name="Agent1"
        )

        session = conversation_manager.get_session(session_id)
        assert session is not None
        assert session.project_id == "test_project"
        assert session.agent_name == "Agent1"

    @pytest.mark.asyncio
    async def test_message_exchange(self, conversation_manager):
        """测试消息交换"""
        session_id = conversation_manager.create_session(
            project_id="test_project",
            user_id="test_user",
            agent_name="Agent1"
        )

        # 发送用户消息
        user_msg = await conversation_manager.add_message(
            session_id=session_id,
            role=MessageRole.USER,
            content="用户消息"
        )

        assert user_msg is not None
        assert user_msg.role == MessageRole.USER

        # 发送Agent消息
        agent_msg = await conversation_manager.add_message(
            session_id=session_id,
            role=MessageRole.AGENT,
            content="Agent响应",
            agent_name="Agent1"
        )

        assert agent_msg is not None
        assert agent_msg.role == MessageRole.AGENT

        # 获取上下文
        context = await conversation_manager.get_conversation_context(session_id)
        assert len(context) == 2

    @pytest.mark.asyncio
    async def test_response_optimization(self, conversation_manager):
        """测试响应优化"""
        session_id = conversation_manager.create_session(
            project_id="test_project",
            user_id="test_user",
            agent_name="Agent1"
        )

        # 添加初始响应
        await conversation_manager.add_message(
            session_id=session_id,
            role=MessageRole.AGENT,
            content="初始响应"
        )

        # 优化响应
        result = await conversation_manager.optimize_response(
            session_id=session_id,
            feedback="需要更详细"
        )

        assert result is not None
        assert result["optimization_count"] == 1
        assert result["feedback"] == "需要更详细"


class TestDatabaseAgentIntegration:
    """测试数据库和Agent集成"""

    @pytest.mark.asyncio
    async def test_agent_memory_persistence(self, temp_db):
        """测试Agent记忆持久化"""
        agent = MockAgent("TestAgent", "TestRole")
        agent.set_database(temp_db)
        agent.set_project_id("test_project")

        # 创建项目
        temp_db.create_project("test_project", "测试需求", "Python", [])

        # 存储记忆
        await agent.remember(
            memory_type="context",
            key="test_key",
            value="test_value",
            importance=8
        )

        # 检索记忆
        memories = await agent.recall(memory_type="context")
        assert len(memories) == 1
        assert memories[0]["memory_key"] == "test_key"

    @pytest.mark.asyncio
    async def test_agent_conversation_persistence(self, temp_db):
        """测试Agent对话持久化"""
        agent = MockAgent("TestAgent", "TestRole")
        agent.set_database(temp_db)
        agent.set_project_id("test_project")

        # 创建项目
        temp_db.create_project("test_project", "测试需求", "Python", [])

        # 记录对话
        await agent.record_conversation(
            turn_id=1,
            role="user",
            content="用户输入",
            tokens=10
        )

        # 获取上下文
        context = await agent.get_conversation_context()
        assert "用户输入" in context


class TestEndToEndWorkflow:
    """测试端到端工作流"""

    @pytest.mark.asyncio
    async def test_project_workflow(self, temp_db, agent_registry):
        """测试完整项目工作流"""
        # 创建项目
        temp_db.create_project("test_project", "测试需求", "Python", [])

        # 创建Agents
        pm = MockAgent("张明", "ProductManager")
        arch = MockAgent("李华", "Architect")
        eng = MockAgent("王伟", "Engineer")

        for agent in [pm, arch, eng]:
            agent.set_database(temp_db)
            agent.set_project_id("test_project")
            agent.set_registry(agent_registry)
            agent.register_self()

        # 模拟工作
        async def mock_callback(data):
            pass

        await pm.work("需求分析", mock_callback)
        await arch.work("架构设计", mock_callback)
        await eng.work("代码实现", mock_callback)

        # 验证
        project = temp_db.get_project("test_project")
        assert project is not None

        tasks = temp_db.get_tasks("test_project")
        assert len(tasks) >= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
