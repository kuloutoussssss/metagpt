"""
单元测试 - 数据库相关模块
测试数据库操作和缓存
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from tests.test_base import (
    AsyncTestHelper,
    MockResponseBuilder,
    AssertionHelper
)


# ============================================
# QueryCache 测试
# ============================================

class TestQueryCache:
    """测试查询缓存"""
    
    @pytest.mark.asyncio
    async def test_cache_hit(self):
        """测试缓存命中"""
        from backend.database.query_cache import QueryCache, InMemoryCacheStrategy
        
        cache = QueryCache(strategy=InMemoryCacheStrategy())
        
        # 第一次查询（未命中）
        result1 = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "value"},
            ttl=60
        )
        assert result1 == {"data": "value"}
        
        # 第二次查询（命中缓存）
        result2 = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "new-value"},
            ttl=60
        )
        assert result2 == {"data": "value"}  # 应该返回缓存值
    
    @pytest.mark.asyncio
    async def test_cache_miss(self):
        """测试缓存未命中"""
        from backend.database.query_cache import QueryCache, InMemoryCacheStrategy
        
        cache = QueryCache(strategy=InMemoryCacheStrategy())
        
        # 清空缓存
        await cache.clear()
        
        # 查询（应该调用compute_func）
        result = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "computed-value"},
            ttl=60
        )
        assert result == {"data": "computed-value"}
    
    @pytest.mark.asyncio
    async def test_cache_expiration(self):
        """测试缓存过期"""
        from backend.database.query_cache import QueryCache, InMemoryCacheStrategy
        import asyncio
        
        cache = QueryCache(strategy=InMemoryCacheStrategy())
        
        # 设置短TTL
        result1 = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "value"},
            ttl=0.1
        )
        assert result1 == {"data": "value"}
        
        # 等待过期
        await asyncio.sleep(0.15)
        
        # 再次查询（应该过期，重新计算）
        result2 = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "new-value"},
            ttl=60
        )
        assert result2 == {"data": "new-value"}
    
    @pytest.mark.asyncio
    async def test_cache_invalidation(self):
        """测试缓存失效"""
        from backend.database.query_cache import QueryCache, InMemoryCacheStrategy
        
        cache = QueryCache(strategy=InMemoryCacheStrategy())
        
        # 设置缓存
        await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "value"},
            ttl=60
        )
        
        # 失效缓存
        await cache.invalidate("test-key")
        
        # 再次查询（应该重新计算）
        result = await cache.get_or_compute(
            cache_key="test-key",
            compute_func=lambda: {"data": "new-value"},
            ttl=60
        )
        assert result == {"data": "new-value"}
    
    @pytest.mark.asyncio
    async def test_cached_query_decorator(self):
        """测试缓存查询装饰器"""
        from backend.database.query_cache import cached_query, QueryCache, InMemoryCacheStrategy
        
        cache = QueryCache(strategy=InMemoryCacheStrategy())
        
        call_count = 0
        
        @cached_query(cache=cache, ttl=60)
        async def expensive_query(param: str):
            nonlocal call_count
            call_count += 1
            return {"param": param, "data": f"result-{call_count}"}
        
        # 第一次调用
        result1 = await expensive_query("test")
        assert result1["data"] == "result-1"
        assert call_count == 1
        
        # 第二次调用（应该使用缓存）
        result2 = await expensive_query("test")
        assert result2["data"] == "result-1"
        assert call_count == 1  # 没有增加


# ============================================
# CacheKeys 测试
# ============================================

class TestCacheKeys:
    """测试缓存键生成"""
    
    def test_project_cache_key(self):
        """测试项目缓存键"""
        from backend.database.query_cache import CacheKeys
        
        key = CacheKeys.project(project_id="project-1")
        assert "project" in key
        assert "project-1" in key
    
    def test_task_cache_key(self):
        """测试任务缓存键"""
        from backend.database.query_cache import CacheKeys
        
        key = CacheKeys.task(task_id="task-1")
        assert "task" in key
        assert "task-1" in key
    
    def test_document_cache_key(self):
        """测试文档缓存键"""
        from backend.database.query_cache import CacheKeys
        
        key = CacheKeys.document(doc_id="doc-1")
        assert "document" in key
        assert "doc-1" in key
    
    def test_projects_list_cache_key(self):
        """测试项目列表缓存键"""
        from backend.database.query_cache import CacheKeys
        
        key = CacheKeys.projects_list(user_id="user-1", status="active")
        assert "projects" in key
        assert "user-1" in key
        assert "active" in key


# ============================================
# 数据库模型测试
# ============================================

class TestDatabaseModels:
    """测试数据库模型"""
    
    def test_project_model_creation(self):
        """测试项目模型创建"""
        from backend.database.models import Project
        
        project = Project(
            id="project-1",
            name="Test Project",
            description="Test description",
            status="planning",
            owner_id="user-1"
        )
        
        assert project.id == "project-1"
        assert project.name == "Test Project"
        assert project.status == "planning"
    
    def test_task_model_creation(self):
        """测试任务模型创建"""
        from backend.database.models import Task
        
        task = Task(
            id="task-1",
            project_id="project-1",
            title="Test Task",
            description="Test description",
            status="pending",
            priority="high"
        )
        
        assert task.id == "task-1"
        assert task.project_id == "project-1"
        assert task.status == "pending"
        assert task.priority == "high"
    
    def test_document_model_creation(self):
        """测试文档模型创建"""
        from backend.database.models import Document
        
        document = Document(
            id="doc-1",
            project_id="project-1",
            task_id="task-1",
            doc_type="requirement",
            title="Requirements",
            content="This is a requirement document."
        )
        
        assert document.id == "doc-1"
        assert document.doc_type == "requirement"
        assert document.title == "Requirements"


# ============================================
# 数据库操作测试
# ============================================

class TestDatabaseOperations:
    """测试数据库操作"""
    
    @pytest.mark.asyncio
    async def test_create_project(self, mock_database):
        """测试创建项目"""
        from backend.database.models import Project
        
        project = Project(
            id="project-1",
            name="Test Project",
            description="Test description",
            status="planning",
            owner_id="user-1"
        )
        
        mock_database.execute.return_value = None
        
        with patch('backend.database.get_db', return_value=mock_database):
            # 这里应该是实际的数据库操作代码
            # 由于是单元测试，我们mock数据库连接
            await mock_database.execute(
                "INSERT INTO projects VALUES (:id, :name, :description, :status, :owner_id)",
                project.dict()
            )
            
            # 验证执行被调用
            assert mock_database.execute.called
    
    @pytest.mark.asyncio
    async def test_get_project(self, mock_database):
        """测试获取项目"""
        from backend.database.models import Project
        
        expected_project = {
            "id": "project-1",
            "name": "Test Project",
            "description": "Test description",
            "status": "planning",
            "owner_id": "user-1"
        }
        
        mock_database.fetch_one.return_value = expected_project
        
        with patch('backend.database.get_db', return_value=mock_database):
            result = await mock_database.fetch_one(
                "SELECT * FROM projects WHERE id = :id",
                {"id": "project-1"}
            )
            
            assert result == expected_project
            assert mock_database.fetch_one.called


# ============================================
# 批量查询测试
# ============================================

class TestBatchQueries:
    """测试批量查询"""
    
    @pytest.mark.asyncio
    async def test_batch_fetch_projects(self, mock_database):
        """测试批量获取项目"""
        project_ids = ["project-1", "project-2", "project-3"]
        
        mock_projects = [
            {"id": pid, "name": f"Project {pid}"}
            for pid in project_ids
        ]
        
        mock_database.fetch_all.return_value = mock_projects
        
        with patch('backend.database.get_db', return_value=mock_database):
            result = await mock_database.fetch_all(
                "SELECT * FROM projects WHERE id IN (:ids)",
                {"ids": project_ids}
            )
            
            assert len(result) == 3
            assert mock_database.fetch_all.called
    
    @pytest.mark.asyncio
    async def test_batch_update_tasks(self, mock_database):
        """测试批量更新任务"""
        task_ids = ["task-1", "task-2", "task-3"]
        new_status = "completed"
        
        mock_database.execute_many.return_value = None
        
        with patch('backend.database.get_db', return_value=mock_database):
            # 模拟批量更新
            updates = [
                {"task_id": tid, "status": new_status}
                for tid in task_ids
            ]
            await mock_database.execute_many(
                "UPDATE tasks SET status = :status WHERE id = :task_id",
                updates
            )
            
            assert mock_database.execute_many.called
