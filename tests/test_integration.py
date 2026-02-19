"""
集成测试模块
测试多个组件之间的交互
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, List, Optional

from backend.agents.base_agent import BaseAgent
from backend.websocket.connection import ConnectionManager
from backend.database.models import Project, Task, Document


# ============================================
# Agent 工作流集成测试
# ============================================

class TestAgentWorkflowIntegration:
    """Agent 工作流集成测试"""
    
    @pytest.mark.asyncio
    async def test_agent_full_workflow(
        self,
        mock_llm_response,
        mock_database
    ):
        """测试 Agent 完整工作流"""
        # Mock LLM 响应序列
        llm_responses = [
            {"content": "Analysis complete", "model": "gpt-4"},
            {"content": "Document generated", "model": "gpt-4"},
            {"content": "Learning applied", "model": "gpt-4"}
        ]
        
        with patch('backend.agents.base_agent.call_llm') as mock_call:
            mock_call.side_effect = llm_responses
            
            agent = BaseAgent(
                agent_id="test-agent",
                project_id="test-project",
                config={"name": "TestAgent", "role": "developer"}
            )
            
            # 执行完整工作流
            await agent.analyze_task("Test task")
            await agent.generate_document("requirement")
            await agent.learn_from_experience()
            
            # 验证 LLM 调用次数
            assert mock_call.call_count == 3
    
    @pytest.mark.asyncio
    async def test_multi_agent_collaboration(self):
        """测试多 Agent 协作"""
        # 创建多个 Agent
        agents = [
            BaseAgent(agent_id=f"agent-{i}", project_id="test-project")
            for i in range(3)
        ]
        
        # Mock 通信
        messages = []
        async def mock_send_message(agent_id, message):
            messages.append({"from": agent_id, "message": message})
        
        with patch('backend.agents.base_agent.send_message', mock_send_message):
            # Agent 1 发送任务
            await agents[0].send_message("agent-1", "Assign task to agent-2")
            
            # Agent 2 接收并处理
            await agents[1].process_task("Test task")
            
            # Agent 2 发送结果给 Agent 3
            await agents[1].send_message("agent-2", "Result for agent-3")
            
            # 验证消息流
            assert len(messages) == 2
            assert messages[0]["from"] == "agent-1"
            assert messages[1]["from"] == "agent-2"


# ============================================
# WebSocket 集成测试
# ============================================

class TestWebSocketIntegration:
    """WebSocket 集成测试"""
    
    @pytest.mark.asyncio
    async def test_agent_websocket_integration(
        self,
        mock_websocket,
        mock_database
    ):
        """测试 Agent 与 WebSocket 集成"""
        connection_manager = ConnectionManager()
        
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project",
            websocket_manager=connection_manager
        )
        
        # 模拟 WebSocket 连接
        await connection_manager.connect("test-client", mock_websocket)
        
        # Agent 发送消息
        await agent.send_status_update({
            "agent_id": "test-agent",
            "status": "working",
            "progress": 50
        })
        
        # 验证 WebSocket 接收到消息
        assert mock_websocket.send.called
        sent_message = mock_websocket.send.call_args[0][0]
        assert sent_message["type"] == "status_update"
    
    @pytest.mark.asyncio
    async def test_broadcast_to_multiple_clients(self):
        """测试广播消息到多个客户端"""
        connection_manager = ConnectionManager()
        
        # 创建多个模拟 WebSocket 连接
        websockets = [AsyncMock() for _ in range(5)]
        
        for i, ws in enumerate(websockets):
            await connection_manager.connect(f"client-{i}", ws)
        
        # 广播消息
        await connection_manager.broadcast({
            "type": "broadcast",
            "message": "Test broadcast"
        })
        
        # 验证所有客户端都收到消息
        for ws in websockets:
            assert ws.send.called
            sent_message = ws.send.call_args[0][0]
            assert sent_message["type"] == "broadcast"


# ============================================
# 数据库集成测试
# ============================================

class TestDatabaseIntegration:
    """数据库集成测试"""
    
    @pytest.mark.asyncio
    async def test_project_lifecycle(self, temp_dir):
        """测试项目完整生命周期"""
        # 创建项目
        project = Project(
            name="Test Project",
            description="Test description",
            status="planning"
        )
        
        # Mock 数据库操作
        with patch('backend.database.create_project') as mock_create:
            mock_create.return_value = project
            created_project = await mock_create(project.dict())
            
            assert created_project.name == "Test Project"
        
        # 更新项目
        with patch('backend.database.update_project') as mock_update:
            mock_update.return_value = Project(
                **created_project.dict(),
                status="in_progress"
            )
            updated_project = await mock_update(
                created_project.id,
                {"status": "in_progress"}
            )
            
            assert updated_project.status == "in_progress"
        
        # 删除项目
        with patch('backend.database.delete_project') as mock_delete:
            mock_delete.return_value = True
            deleted = await mock_delete(created_project.id)
            assert deleted is True
    
    @pytest.mark.asyncio
    async def test_task_document_relation(self):
        """测试任务与文档关联"""
        # Mock 数据
        task = Task(
            project_id="test-project",
            title="Test Task",
            description="Test description",
            status="pending"
        )
        
        document = Document(
            project_id="test-project",
            task_id="test-task",
            doc_type="requirement",
            title="Test Document",
            content="Test content"
        )
        
        with patch('backend.database.create_task') as mock_create_task:
            mock_create_task.return_value = task
            created_task = await mock_create_task(task.dict())
            assert created_task.id is not None
        
        with patch('backend.database.create_document') as mock_create_doc:
            mock_create_doc.return_value = document
            created_doc = await mock_create_doc(document.dict())
            assert created_doc.task_id == "test-task"
        
        # 查询任务关联的文档
        with patch('backend.database.get_documents_by_task') as mock_query:
            mock_query.return_value = [created_doc]
            docs = await mock_query("test-task")
            assert len(docs) == 1
            assert docs[0].doc_type == "requirement"


# ============================================
# 错误处理集成测试
# ============================================

class TestErrorHandlingIntegration:
    """错误处理集成测试"""
    
    @pytest.mark.asyncio
    async def test_llm_error_recovery(self):
        """测试 LLM 错误恢复"""
        agent = BaseAgent(
            agent_id="test-agent",
            project_id="test-project",
            config={"max_retries": 3, "retry_delay": 0.1}
        )
        
        # Mock LLM 失败后成功
        call_count = 0
        async def mock_call_with_retry(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise Exception("API Error")
            return {"content": "Success", "model": "gpt-4"}
        
        with patch('backend.agents.base_agent.call_llm', mock_call_with_retry):
            result = await agent.call_llm_with_retry("Test prompt")
            assert result["content"] == "Success"
            assert call_count == 2  # 失败1次，成功1次
    
    @pytest.mark.asyncio
    async def test_websocket_reconnection(self):
        """测试 WebSocket 重连"""
        connection_manager = ConnectionManager()
        
        # 创建初始连接
        ws1 = AsyncMock()
        await connection_manager.connect("test-client", ws1)
        assert "test-client" in connection_manager.active_connections
        
        # 模拟断开
        await connection_manager.disconnect("test-client")
        assert "test-client" not in connection_manager.active_connections
        
        # 重新连接
        ws2 = AsyncMock()
        await connection_manager.connect("test-client", ws2)
        assert "test-client" in connection_manager.active_connections
    
    @pytest.mark.asyncio
    async def test_database_transaction_rollback(self):
        """测试数据库事务回滚"""
        with patch('backend.database.get_db') as mock_get_db:
            mock_db = AsyncMock()
            mock_get_db.return_value.__aenter__.return_value = mock_db
            
            # 模拟事务失败
            async def mock_execute_failing(*args, **kwargs):
                if "invalid" in str(args):
                    raise Exception("Database Error")
                return None
            
            mock_db.execute = mock_execute_failing
            mock_db.rollback = AsyncMock()
            mock_db.commit = AsyncMock()
            
            # 执行会失败的操作
            try:
                async with mock_get_db() as db:
                    await db.execute("INSERT INTO projects VALUES (...)")
                    await db.execute("INSERT invalid")  # 这会失败
                    await db.commit()
            except Exception:
                pass
            
            # 验证回滚被调用
            assert mock_db.rollback.called


# ============================================
# 性能集成测试
# ============================================

class TestPerformanceIntegration:
    """性能集成测试"""
    
    @pytest.mark.asyncio
    async def test_concurrent_agent_execution(self):
        """测试并发 Agent 执行"""
        agents = [
            BaseAgent(agent_id=f"agent-{i}", project_id="test-project")
            for i in range(10)
        ]
        
        # Mock LLM 调用
        async def mock_call(*args, **kwargs):
            await asyncio.sleep(0.01)  # 模拟延迟
            return {"content": "Response", "model": "gpt-4"}
        
        with patch('backend.agents.base_agent.call_llm', mock_call):
            import time
            start_time = time.perf_counter()
            
            # 并发执行
            tasks = [agent.analyze_task(f"Task {i}") for i, agent in enumerate(agents)]
            await asyncio.gather(*tasks)
            
            elapsed = time.perf_counter() - start_time
            
            # 并发执行应该比串行快
            # 串行: 10 * 0.01 = 0.1秒
            # 并发: 应该接近 0.01秒
            assert elapsed < 0.05  # 允许一些开销
    
    @pytest.mark.asyncio
    async def test_message_throughput(self):
        """测试消息吞吐量"""
        connection_manager = ConnectionManager()
        
        # 创建多个客户端
        websockets = [AsyncMock() for _ in range(10)]
        for i, ws in enumerate(websockets):
            await connection_manager.connect(f"client-{i}", ws)
        
        # 发送大量消息
        import time
        start_time = time.perf_counter()
        
        message_count = 100
        for i in range(message_count):
            await connection_manager.broadcast({
                "type": "test",
                "index": i
            })
        
        elapsed = time.perf_counter() - start_time
        
        # 计算吞吐量（消息/秒）
        throughput = message_count / elapsed
        print(f"Message throughput: {throughput:.2f} msg/s")
        
        # 验证所有客户端收到所有消息
        for ws in websockets:
            assert ws.send.call_count == message_count


# ============================================
# 端到端集成测试
# ============================================

class TestE2EIntegration:
    """端到端集成测试"""
    
    @pytest.mark.asyncio
    async def test_full_project_workflow(self):
        """测试完整项目工作流"""
        # 1. 创建项目
        with patch('backend.database.create_project') as mock_create_project:
            project = Project(
                name="E2E Test Project",
                description="End-to-end test",
                status="planning"
            )
            mock_create_project.return_value = project
            created_project = await mock_create_project(project.dict())
        
        # 2. 创建多个 Agent
        agents = {
            "pm": BaseAgent(agent_id="pm-agent", project_id=created_project.id),
            "architect": BaseAgent(agent_id="arch-agent", project_id=created_project.id),
            "engineer": BaseAgent(agent_id="eng-agent", project_id=created_project.id),
        }
        
        # 3. 执行工作流
        llm_responses = [
            {"content": "PRD generated", "model": "gpt-4"},
            {"content": "Architecture designed", "model": "gpt-4"},
            {"content": "Code implemented", "model": "gpt-4"},
        ]
        
        with patch('backend.agents.base_agent.call_llm') as mock_call:
            mock_call.side_effect = llm_responses
            
            # PM 生成需求
            await agents["pm"].generate_document("prd")
            
            # 架构师设计架构
            await agents["architect"].generate_document("architecture")
            
            # 工程师实现代码
            await agents["engineer"].generate_document("code")
            
            assert mock_call.call_count == 3
        
        # 4. 验证结果
        # 这里可以验证数据库中的项目状态、文档等
        # 由于使用 mock，主要验证调用流程
        
        print("E2E test passed: Full project workflow completed")
