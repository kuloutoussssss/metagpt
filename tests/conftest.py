"""
测试配置文件
配置测试环境和工具
"""

import pytest
import os
from pathlib import Path
from typing import Dict, List

# ============================================
# 测试环境配置
# ============================================

class TestConfig:
    """测试配置类"""
    
    # 测试数据库配置
    DATABASE_URL = "sqlite:///:memory:"
    TEST_DB_PATH = ":memory:"
    
    # 测试API配置
    API_BASE_URL = "http://localhost:8000"
    API_V1_PREFIX = "/api/v1"
    
    # 测试超时配置
    DEFAULT_TIMEOUT = 30  # 秒
    ASYNC_TIMEOUT = 60    # 秒
    
    # Mock LLM配置
    MOCK_LLM_ENABLED = True
    MOCK_LLM_RESPONSE_DELAY = 0.05  # 秒
    
    # WebSocket测试配置
    WS_URL = "ws://localhost:8000/ws"
    WS_RECONNECT_DELAY = 1  # 秒
    WS_MAX_RECONNECTS = 3
    
    # 性能测试配置
    PERF_ITERATIONS = 10
    PERF_WARMUP = 2
    PERF_MAX_DURATION = 5  # 秒
    
    # 数据目录
    TEST_DATA_DIR = Path(__file__).parent / "data"
    TEST_OUTPUT_DIR = Path(__file__).parent / "output"
    
    @classmethod
    def setup(cls):
        """设置测试环境"""
        # 创建测试目录
        cls.TEST_DATA_DIR.mkdir(exist_ok=True)
        cls.TEST_OUTPUT_DIR.mkdir(exist_ok=True)
        
        # 设置环境变量
        os.environ["TESTING"] = "true"
        os.environ["DATABASE_URL"] = cls.DATABASE_URL
        os.environ["MOCK_LLM"] = "true"
    
    @classmethod
    def teardown(cls):
        """清理测试环境"""
        # 删除环境变量
        os.environ.pop("TESTING", None)
        os.environ.pop("DATABASE_URL", None)
        os.environ.pop("MOCK_LLM", None)


# ============================================
# Pytest 配置
# ============================================

def pytest_configure(config):
    """Pytest 配置钩子"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "e2e: marks tests as end-to-end tests"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests as performance tests"
    )


def pytest_collection_modifyitems(config, items):
    """修改测试收集项"""
    for item in items:
        # 自动添加标记
        if "test_integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "test_e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        elif "test_performance" in str(item.fspath):
            item.add_marker(pytest.mark.performance)
        else:
            item.add_marker(pytest.mark.unit)


# ============================================
# 测试数据
# ============================================

class TestData:
    """测试数据类"""
    
    # 模拟用户数据
    MOCK_USERS = [
        {
            "id": "user-1",
            "username": "testuser",
            "email": "test@example.com",
            "role": "admin"
        },
        {
            "id": "user-2",
            "username": "developer",
            "email": "dev@example.com",
            "role": "developer"
        }
    ]
    
    # 模拟项目数据
    MOCK_PROJECTS = [
        {
            "id": "project-1",
            "name": "Test Project",
            "description": "A test project",
            "status": "planning",
            "owner_id": "user-1"
        },
        {
            "id": "project-2",
            "name": "Another Project",
            "description": "Another test project",
            "status": "in_progress",
            "owner_id": "user-1"
        }
    ]
    
    # 模拟任务数据
    MOCK_TASKS = [
        {
            "id": "task-1",
            "project_id": "project-1",
            "title": "Test Task",
            "description": "A test task",
            "status": "pending",
            "priority": "high"
        }
    ]
    
    # 模拟文档数据
    MOCK_DOCUMENTS = [
        {
            "id": "doc-1",
            "project_id": "project-1",
            "task_id": "task-1",
            "doc_type": "requirement",
            "title": "Requirements",
            "content": "This is a requirement document."
        }
    ]
    
    # 模拟LLM响应
    MOCK_LLM_RESPONSES = {
        "analysis": "Analysis complete. The task is well-defined.",
        "document": "Generated document content here.",
        "code": "def hello():\n    return 'Hello World'",
        "error": "I encountered an error while processing."
    }
    
    @classmethod
    def get_user(cls, user_id: str) -> Dict:
        """获取用户数据"""
        for user in cls.MOCK_USERS:
            if user["id"] == user_id:
                return user
        return None
    
    @classmethod
    def get_project(cls, project_id: str) -> Dict:
        """获取项目数据"""
        for project in cls.MOCK_PROJECTS:
            if project["id"] == project_id:
                return project
        return None


# ============================================
# 测试工具
# ============================================

class TestHelper:
    """测试辅助类"""
    
    @staticmethod
    def generate_random_id(prefix: str = "test") -> str:
        """生成随机ID"""
        import uuid
        return f"{prefix}-{uuid.uuid4().hex[:8]}"
    
    @staticmethod
    def create_test_project(name: str = None) -> Dict:
        """创建测试项目"""
        return {
            "id": TestHelper.generate_random_id("project"),
            "name": name or "Test Project",
            "description": "Test description",
            "status": "planning",
            "owner_id": "test-user"
        }
    
    @staticmethod
    def create_test_task(project_id: str) -> Dict:
        """创建测试任务"""
        return {
            "id": TestHelper.generate_random_id("task"),
            "project_id": project_id,
            "title": "Test Task",
            "description": "Test description",
            "status": "pending"
        }
    
    @staticmethod
    def create_test_document(project_id: str, doc_type: str = "requirement") -> Dict:
        """创建测试文档"""
        return {
            "id": TestHelper.generate_random_id("doc"),
            "project_id": project_id,
            "doc_type": doc_type,
            "title": f"Test {doc_type}",
            "content": f"This is a test {doc_type} document."
        }


# ============================================
# 导出
# ============================================

__all__ = [
    "TestConfig",
    "TestData",
    "TestHelper",
]
