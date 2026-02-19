"""
单元测试 - Agent相关模块
测试Agent的核心功能
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from tests.test_base import (
    AsyncTestHelper,
    MockResponseBuilder,
    AssertionHelper,
    PerformanceTestHelper
)


# ============================================
# BaseAgent 测试
# ============================================

class TestBaseAgent:
    """测试 BaseAgent 基础功能"""
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """测试Agent初始化"""
        from backend.agents.base_agent import BaseAgent
        
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project",
            config={
                "name": "TestAgent",
                "role": "developer"
            }
        )
        
        assert agent.agent_id == "test-agent"
        assert agent.project_id == "test-project"
        assert agent.config["name"] == "TestAgent"
        assert agent.config["role"] == "developer"
    
    @pytest.mark.asyncio
    async def test_call_llm(self, mock_llm_response):
        """测试 LLM 调用"""
        from backend.agents.base_agent import BaseAgent
        
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project"
        )
        
        with patch('backend.agents.base_agent.call_llm', return_value=mock_llm_response):
            result = await agent.call_llm("Test prompt")
            assert result["content"] == "Mock response content"
    
    @pytest.mark.asyncio
    async def test_agent_state_transitions(self):
        """测试Agent状态转换"""
        from backend.agents.base_agent import BaseAgent
        
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project"
        )
        
        # 初始状态
        assert agent.state == "idle"
        
        # 转换到工作状态
        await agent.set_state("working")
        assert agent.state == "working"
        
        # 转换回空闲状态
        await agent.set_state("idle")
        assert agent.state == "idle"


# ============================================
# DocumentGenerationHelper 测试
# ============================================

class TestDocumentGenerationHelper:
    """测试文档生成辅助功能"""
    
    @pytest.mark.asyncio
    async def test_document_generation_with_cache(self):
        """测试带缓存的文档生成"""
        from backend.agents.agent_workflow import DocumentGenerationHelper
        
        helper = DocumentGenerationHelper()
        
        # 第一次生成
        doc1 = await helper.generate_document(
            doc_type="requirement",
            content="Test content",
            use_cache=True
        )
        assert doc1 is not None
        
        # 第二次生成（应该使用缓存）
        doc2 = await helper.generate_document(
            doc_type="requirement",
            content="Test content",
            use_cache=True
        )
        assert doc2 is not None
        assert doc1 == doc2
    
    @pytest.mark.asyncio
    async def test_document_generation_in_chunks(self):
        """测试分段生成文档"""
        from backend.agents.agent_workflow import DocumentGenerationHelper
        
        helper = DocumentGenerationHelper()
        
        chunks = ["Chunk 1", "Chunk 2", "Chunk 3"]
        doc = await helper.generate_document_in_chunks(
            chunks=chunks,
            doc_type="requirement"
        )
        
        assert doc is not None
        assert "Chunk 1" in doc
        assert "Chunk 2" in doc
        assert "Chunk 3" in doc


# ============================================
# LearningHelper 测试
# ============================================

class TestLearningHelper:
    """测试学习辅助功能"""
    
    @pytest.mark.asyncio
    async def test_apply_experience(self):
        """测试应用经验"""
        from backend.agents.agent_workflow import LearningHelper
        
        helper = LearningHelper()
        
        experience = {
            "pattern": "Always validate inputs",
            "success_rate": 0.95
        }
        
        await helper.record_experience(experience)
        
        # 验证经验已记录
        experiences = await helper.get_experiences()
        assert len(experiences) == 1
        assert experiences[0]["pattern"] == "Always validate inputs"
    
    @pytest.mark.asyncio
    async def test_learn_from_tasks(self):
        """测试从任务中学习"""
        from backend.agents.agent_workflow import LearningHelper
        
        helper = LearningHelper()
        
        task = {
            "id": "task-1",
            "status": "completed",
            "success": True,
            "duration": 10.5
        }
        
        await helper.learn_from_task(task)
        
        # 验证学习结果
        insights = await helper.get_insights()
        assert len(insights) > 0


# ============================================
# AgentWorkflowManager 测试
# ============================================

class TestAgentWorkflowManager:
    """测试工作流管理器"""
    
    @pytest.mark.asyncio
    async def test_workflow_execution(self):
        """测试工作流执行"""
        from backend.agents.agent_workflow import AgentWorkflowManager, AgentWorkflowStep
        
        manager = AgentWorkflowManager()
        
        # 创建工作流步骤
        steps = [
            AgentWorkflowStep(
                name="analyze",
                execute=lambda: "Analysis complete"
            ),
            AgentWorkflowStep(
                name="generate",
                execute=lambda: "Document generated"
            ),
            AgentWorkflowStep(
                name="review",
                execute=lambda: "Review complete"
            )
        ]
        
        # 执行工作流
        results = await manager.execute_workflow(steps)
        
        assert len(results) == 3
        assert "Analysis complete" in results
        assert "Document generated" in results
        assert "Review complete" in results
    
    @pytest.mark.asyncio
    async def test_workflow_with_retry(self):
        """测试带重试的工作流"""
        from backend.agents.agent_workflow import AgentWorkflowManager, AgentWorkflowStep
        
        manager = AgentWorkflowManager()
        
        # 创建会失败一次后成功的步骤
        call_count = 0
        async def failing_step():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise Exception("First attempt fails")
            return "Success on retry"
        
        step = AgentWorkflowStep(
            name="failing_step",
            execute=failing_step,
            max_retries=3
        )
        
        # 执行工作流
        results = await manager.execute_workflow([step])
        
        assert "Success on retry" in results
        assert call_count == 2


# ============================================
# MessageQueueCleaner 测试
# ============================================

class TestMessageQueueCleaner:
    """测试消息队列清理器"""
    
    @pytest.mark.asyncio
    async def test_queue_size_cleanup(self):
        """测试按大小清理队列"""
        from backend.agents.message_queue_cleaner import MessageQueueCleaner
        
        cleaner = MessageQueueCleaner(max_size=100)
        
        # 添加消息
        for i in range(150):
            await cleaner.add_message(f"Message {i}")
        
        # 清理
        await cleaner.cleanup()
        
        # 验证清理结果
        size = await cleaner.get_queue_size()
        assert size <= 100
    
    @pytest.mark.asyncio
    async def test_queue_time_cleanup(self):
        """测试按时间清理队列"""
        from backend.agents.message_queue_cleaner import MessageQueueCleaner
        import time
        
        cleaner = MessageQueueCleaner(max_age_seconds=1)
        
        # 添加消息
        await cleaner.add_message("Old message")
        time.sleep(1.5)
        await cleaner.add_message("New message")
        
        # 清理
        await cleaner.cleanup()
        
        # 验证清理结果
        messages = await cleaner.get_messages()
        assert len(messages) == 1
        assert "New message" in messages[0]


# ============================================
# 性能测试
# ============================================

class TestAgentPerformance:
    """Agent性能测试"""
    
    @pytest.mark.performance
    @pytest.mark.asyncio
    async def test_llm_call_performance(self):
        """测试 LLM 调用性能"""
        from backend.agents.base_agent import BaseAgent
        
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project"
        )
        
        async def mock_llm_call(*args, **kwargs):
            await asyncio.sleep(0.01)
            return {"content": "Response"}
        
        with patch('backend.agents.base_agent.call_llm', mock_llm_call):
            execution_time = await PerformanceTestHelper.measure_async_execution(
                agent.call_llm("Test prompt")
            )
            
            PerformanceTestHelper.assert_execution_time(
                execution_time,
                max_time=0.05,
                msg="LLM call should complete within 50ms"
            )
    
    @pytest.mark.performance
    @pytest.mark.asyncio
    async def test_workflow_execution_performance(self):
        """测试工作流执行性能"""
        from backend.agents.agent_workflow import AgentWorkflowManager, AgentWorkflowStep
        
        manager = AgentWorkflowManager()
        
        # 创建工作流步骤
        steps = [
            AgentWorkflowStep(
                name=f"step-{i}",
                execute=lambda i=i: f"Step {i}"
            )
            for i in range(10)
        ]
        
        # 测量执行时间
        execution_time = await PerformanceTestHelper.measure_async_execution(
            manager.execute_workflow(steps)
        )
        
        PerformanceTestHelper.assert_execution_time(
            execution_time,
            max_time=0.1,
            msg="Workflow execution should complete within 100ms"
        )
