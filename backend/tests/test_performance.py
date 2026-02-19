"""
性能基准测试
测试系统各模块的性能指标
"""
import pytest
import tempfile
import os
import time
import asyncio
from pathlib import Path

from database.database import Database
from agents.base_agent import BaseAgent
from agents.agent_registry import AgentRegistry
from agents.meeting_manager import get_meeting_manager, AgendaItem
from agents.conversation_manager import get_conversation_manager, MessageRole


class MockAgent(BaseAgent):
    """模拟Agent用于性能测试"""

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


class TestDatabasePerformance:
    """测试数据库性能"""

    def test_bulk_project_creation(self, temp_db):
        """测试批量创建项目"""
        start_time = time.time()

        for i in range(100):
            temp_db.create_project(
                project_id=f"proj_{i}",
                requirement=f"需求{i}",
                language="Python",
                tech_stack=["FastAPI"]
            )

        elapsed = time.time() - start_time

        # 100个项目应在2秒内完成
        assert elapsed < 2.0, f"批量创建100个项目耗时: {elapsed:.2f}秒"
        print(f"批量创建100个项目耗时: {elapsed:.2f}秒")

    def test_bulk_memory_creation(self, temp_db):
        """测试批量创建记忆"""
        temp_db.create_project("test_project", "需求", "Python", [])

        start_time = time.time()

        for i in range(1000):
            temp_db.create_memory(
                project_id="test_project",
                agent_name="TestAgent",
                agent_role="TestRole",
                memory_type="context",
                memory_key=f"key_{i}",
                memory_value=f"value_{i}",
                importance=5
            )

        elapsed = time.time() - start_time

        # 1000条记忆应在3秒内完成
        assert elapsed < 3.0, f"批量创建1000条记忆耗时: {elapsed:.2f}秒"
        print(f"批量创建1000条记忆耗时: {elapsed:.2f}秒")

    def test_memory_query_performance(self, temp_db):
        """测试记忆查询性能"""
        temp_db.create_project("test_project", "需求", "Python", [])

        # 创建大量记忆
        for i in range(1000):
            temp_db.create_memory(
                project_id="test_project",
                agent_name="TestAgent",
                agent_role="TestRole",
                memory_type="context",
                memory_key=f"key_{i}",
                memory_value=f"value_{i}",
                importance=i % 10
            )

        # 测试查询性能
        start_time = time.time()

        memories = temp_db.get_memories(
            project_id="test_project",
            agent_name="TestAgent",
            min_importance=7
        )

        elapsed = time.time() - start_time

        # 查询应在0.5秒内完成
        assert elapsed < 0.5, f"查询记忆耗时: {elapsed:.2f}秒"
        print(f"查询记忆耗时: {elapsed:.2f}秒，返回{len(memories)}条")

    def test_conversation_query_performance(self, temp_db):
        """测试对话查询性能"""
        temp_db.create_project("test_project", "需求", "Python", [])

        # 创建大量对话记录
        for i in range(1000):
            temp_db.create_conversation(
                project_id="test_project",
                agent_name="TestAgent",
                agent_role="TestRole",
                turn_id=i,
                role="user" if i % 2 == 0 else "assistant",
                content=f"对话{i}",
                tokens=10
            )

        # 测试查询性能
        start_time = time.time()

        conversations = temp_db.get_conversations(
            project_id="test_project",
            agent_name="TestAgent",
            limit=100
        )

        elapsed = time.time() - start_time

        # 查询应在0.5秒内完成
        assert elapsed < 0.5, f"查询对话耗时: {elapsed:.2f}秒"
        print(f"查询对话耗时: {elapsed:.2f}秒，返回{len(conversations)}条")


class TestAgentPerformance:
    """测试Agent性能"""

    @pytest.mark.asyncio
    async def test_message_throughput(self):
        """测试消息吞吐量"""
        registry = AgentRegistry()

        agent1 = MockAgent("Agent1", "Role1")
        agent2 = MockAgent("Agent2", "Role2")

        agent1.set_registry(registry)
        agent2.set_registry(registry)

        agent1.register_self()
        agent2.register_self()

        # 测试发送100条消息
        start_time = time.time()

        for i in range(100):
            await agent1.send_message(
                receiver_name="Agent2",
                message_type="test",
                content={"index": i}
            )

        elapsed = time.time() - start_time

        # 100条消息应在1秒内发送完成
        assert elapsed < 1.0, f"发送100条消息耗时: {elapsed:.2f}秒"
        print(f"发送100条消息耗时: {elapsed:.2f}秒")

    @pytest.mark.asyncio
    async def test_concurrent_agent_work(self):
        """测试并发Agent工作"""
        agents = [MockAgent(f"Agent{i}", "Role{i}") for i in range(10)]

        async def mock_callback(data):
            pass

        # 测试并发执行
        start_time = time.time()

        tasks = [agent.work(f"任务{i}", mock_callback) for i, agent in enumerate(agents)]
        await asyncio.gather(*tasks)

        elapsed = time.time() - start_time

        # 10个Agent并发工作应在2秒内完成
        assert elapsed < 2.0, f"10个Agent并发工作耗时: {elapsed:.2f}秒"
        print(f"10个Agent并发工作耗时: {elapsed:.2f}秒")


class TestMeetingPerformance:
    """测试会议性能"""

    @pytest.mark.asyncio
    async def test_meeting_creation_performance(self):
        """测试会议创建性能"""
        meeting_manager = get_meeting_manager()

        start_time = time.time()

        for i in range(50):
            meeting_manager.schedule_meeting(
                topic=f"会议{i}",
                participants=[f"Agent{j}" for j in range(5)],
                agenda=[AgendaItem.STATUS_SYNC]
            )

        elapsed = time.time() - start_time

        # 50个会议应在1秒内创建完成
        assert elapsed < 1.0, f"创建50个会议耗时: {elapsed:.2f}秒"
        print(f"创建50个会议耗时: {elapsed:.2f}秒")

    @pytest.mark.asyncio
    async def test_concurrent_meetings(self):
        """测试并发会议"""
        meeting_manager = get_meeting_manager()

        # 创建多个会议
        meeting_ids = []
        for i in range(10):
            meeting_id = meeting_manager.schedule_meeting(
                topic=f"会议{i}",
                participants=[f"Agent{j}" for j in range(5)],
                agenda=[AgendaItem.STATUS_SYNC]
            )
            meeting_ids.append(meeting_id)

        # 并发完成会议
        start_time = time.time()

        tasks = [
            meeting_manager.complete_meeting(meeting_id, f"会议{i}完成")
            for i, meeting_id in enumerate(meeting_ids)
        ]
        await asyncio.gather(*tasks)

        elapsed = time.time() - start_time

        # 10个会议应在1秒内完成
        assert elapsed < 1.0, f"完成10个会议耗时: {elapsed:.2f}秒"
        print(f"完成10个会议耗时: {elapsed:.2f}秒")


class TestConversationPerformance:
    """测试对话性能"""

    @pytest.mark.asyncio
    async def test_message_exchange_performance(self):
        """测试消息交换性能"""
        conv_manager = get_conversation_manager()

        session_id = conv_manager.create_session(
            project_id="test_project",
            user_id="test_user",
            agent_name="Agent1"
        )

        # 测试发送100条消息
        start_time = time.time()

        for i in range(100):
            await conv_manager.add_message(
                session_id=session_id,
                role=MessageRole.USER if i % 2 == 0 else MessageRole.AGENT,
                content=f"消息{i}"
            )

        elapsed = time.time() - start_time

        # 100条消息应在1秒内发送完成
        assert elapsed < 1.0, f"发送100条消息耗时: {elapsed:.2f}秒"
        print(f"发送100条消息耗时: {elapsed:.2f}秒")

    @pytest.mark.asyncio
    async def test_conversation_context_performance(self):
        """测试对话上下文性能"""
        conv_manager = get_conversation_manager()

        session_id = conv_manager.create_session(
            project_id="test_project",
            user_id="test_user",
            agent_name="Agent1"
        )

        # 添加大量消息
        for i in range(1000):
            await conv_manager.add_message(
                session_id=session_id,
                role=MessageRole.USER if i % 2 == 0 else MessageRole.AGENT,
                content=f"消息{i}"
            )

        # 测试查询性能
        start_time = time.time()

        context = await conv_manager.get_conversation_context(
            session_id=session_id,
            max_messages=100
        )

        elapsed = time.time() - start_time

        # 查询应在0.1秒内完成
        assert elapsed < 0.1, f"查询对话上下文耗时: {elapsed:.2f}秒"
        print(f"查询对话上下文耗时: {elapsed:.2f}秒，返回{len(context)}条")


class TestSystemPerformance:
    """测试系统整体性能"""

    @pytest.mark.asyncio
    async def test_end_to_end_workflow_performance(self, temp_db):
        """测试端到端工作流性能"""
        # 创建项目
        temp_db.create_project("test_project", "测试需求", "Python", [])

        # 创建Agents
        registry = AgentRegistry()
        agents = [MockAgent(f"Agent{i}", "Role{i}") for i in range(5)]

        for agent in agents:
            agent.set_database(temp_db)
            agent.set_project_id("test_project")
            agent.set_registry(registry)
            agent.register_self()

        # 模拟工作流
        start_time = time.time()

        async def mock_callback(data):
            pass

        # 并发执行任务
        tasks = [agent.work(f"任务{i}", mock_callback) for i, agent in enumerate(agents)]
        await asyncio.gather(*tasks)

        # Agents间通信
        for i in range(5):
            await agents[i].send_message(
                receiver_name=f"Agent{(i+1)%5}",
                message_type="test",
                content={"index": i}
            )

        # 处理消息
        for agent in agents:
            await agent.process_messages()

        elapsed = time.time() - start_time

        # 整个工作流应在3秒内完成
        assert elapsed < 3.0, f"端到端工作流耗时: {elapsed:.2f}秒"
        print(f"端到端工作流耗时: {elapsed:.2f}秒")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
