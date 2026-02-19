"""
测试基础设施基类
提供通用的测试工具和fixture
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
from unittest.mock import Mock, AsyncMock, patch
import tempfile
import os
from pathlib import Path


# ============================================
# Pytest Fixtures
# ============================================

@pytest.fixture
def event_loop() -> Generator:
    """创建事件循环 fixture"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """创建临时目录 fixture"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_llm_response():
    """Mock LLM 响应"""
    return {
        "content": "Mock response content",
        "usage": {
            "prompt_tokens": 100,
            "completion_tokens": 50,
            "total_tokens": 150
        },
        "model": "gpt-4",
        "finish_reason": "stop"
    }


@pytest.fixture
def mock_agent_config():
    """Mock Agent 配置"""
    return {
        "name": "TestAgent",
        "role": "developer",
        "llm_config": {
            "model": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 2000
        }
    }


@pytest.fixture
async def mock_websocket():
    """Mock WebSocket 连接"""
    ws = AsyncMock()
    ws.send = AsyncMock()
    ws.close = AsyncMock()
    ws.closed = False
    return ws


@pytest.fixture
def mock_database():
    """Mock 数据库连接"""
    db = AsyncMock()
    db.execute = AsyncMock()
    db.fetch_one = AsyncMock()
    db.fetch_all = AsyncMock()
    db.fetch_val = AsyncMock()
    db.execute_many = AsyncMock()
    db.transaction = AsyncMock()
    return db


# ============================================
# 测试工具类
# ============================================

class AsyncTestHelper:
    """异步测试辅助类"""
    
    @staticmethod
    async def wait_for_condition(
        condition: callable,
        timeout: float = 5.0,
        interval: float = 0.1,
        error_message: str = "Condition not met"
    ) -> None:
        """
        等待条件满足
        
        Args:
            condition: 条件函数
            timeout: 超时时间（秒）
            interval: 检查间隔（秒）
            error_message: 错误消息
        """
        start_time = asyncio.get_event_loop().time()
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            if condition():
                return
            await asyncio.sleep(interval)
        raise TimeoutError(error_message)
    
    @staticmethod
    async def run_with_timeout(
        coro,
        timeout: float = 5.0,
        error_message: str = "Operation timed out"
    ):
        """
        带超时运行协程
        
        Args:
            coro: 协程
            timeout: 超时时间（秒）
            error_message: 错误消息
        """
        try:
            return await asyncio.wait_for(coro, timeout=timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(error_message)
    
    @staticmethod
    async def gather_with_exceptions(*coros):
        """
        收集所有结果，包括异常
        
        Args:
            *coros: 协程列表
        """
        results = await asyncio.gather(*coros, return_exceptions=True)
        return results


class MockResponseBuilder:
    """Mock 响应构建器"""
    
    @staticmethod
    def create_llm_response(
        content: str = "Test response",
        model: str = "gpt-4",
        finish_reason: str = "stop",
        prompt_tokens: int = 100,
        completion_tokens: int = 50
    ) -> dict:
        """创建 Mock LLM 响应"""
        return {
            "content": content,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            },
            "model": model,
            "finish_reason": finish_reason
        }
    
    @staticmethod
    def create_error_response(
        error_type: str = "api_error",
        message: str = "Test error"
    ) -> dict:
        """创建 Mock 错误响应"""
        return {
            "error": {
                "type": error_type,
                "message": message
            }
        }
    
    @staticmethod
    def create_document(
        project_id: str = "test-project",
        doc_type: str = "requirement",
        title: str = "Test Document",
        content: str = "Test content"
    ) -> dict:
        """创建 Mock 文档"""
        return {
            "id": "test-doc-id",
            "project_id": project_id,
            "doc_type": doc_type,
            "title": title,
            "content": content,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        }


class TestDataManager:
    """测试数据管理器"""
    
    @staticmethod
    def load_json_test_data(filename: str) -> dict:
        """加载 JSON 测试数据"""
        test_data_dir = Path(__file__).parent / "data"
        test_file = test_data_dir / f"{filename}.json"
        
        if not test_file.exists():
            # 返回默认数据
            return {}
        
        import json
        with open(test_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def save_json_test_data(filename: str, data: dict) -> None:
        """保存 JSON 测试数据"""
        test_data_dir = Path(__file__).parent / "data"
        test_data_dir.mkdir(exist_ok=True)
        test_file = test_data_dir / f"{filename}.json"
        
        import json
        with open(test_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


# ============================================
# 测试上下文管理器
# ============================================

class MockLLMContext:
    """Mock LLM 上下文管理器"""
    
    def __init__(self, responses: list = None):
        self.responses = responses or []
        self.response_index = 0
        self.call_count = 0
        self.prompts = []
    
    def __enter__(self):
        self.patcher = patch('backend.agents.base_agent.call_llm')
        self.mock_call = self.patcher.start()
        self.mock_call.side_effect = self._mock_call_llm
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.patcher.stop()
    
    def _mock_call_llm(self, *args, **kwargs):
        self.call_count += 1
        self.prompts.append({"args": args, "kwargs": kwargs})
        
        if self.response_index < len(self.responses):
            response = self.responses[self.response_index]
            self.response_index += 1
            return response
        
        return MockResponseBuilder.create_llm_response()


class MockDatabaseContext:
    """Mock 数据库上下文管理器"""
    
    def __init__(self, data: dict = None):
        self.data = data or {}
        self.operations = []
    
    def __enter__(self):
        self.patcher = patch('backend.database.get_db')
        self.mock_db = self.patcher.start()
        self.mock_db.return_value.__aenter__.return_value = self._create_mock_db()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.patcher.stop()
    
    def _create_mock_db(self):
        db = AsyncMock()
        
        async def mock_execute(*args, **kwargs):
            self.operations.append({"type": "execute", "args": args, "kwargs": kwargs})
            return None
        
        async def mock_fetch_one(*args, **kwargs):
            self.operations.append({"type": "fetch_one", "args": args, "kwargs": kwargs})
            return self.data.get("fetch_one")
        
        async def mock_fetch_all(*args, **kwargs):
            self.operations.append({"type": "fetch_all", "args": args, "kwargs": kwargs})
            return self.data.get("fetch_all", [])
        
        db.execute = mock_execute
        db.fetch_one = mock_fetch_one
        db.fetch_all = mock_fetch_all
        return db
    
    def get_operations(self) -> list:
        """获取所有数据库操作"""
        return self.operations


# ============================================
# 测试断言辅助
# ============================================

class AssertionHelper:
    """断言辅助类"""
    
    @staticmethod
    def assert_dict_subset(expected: dict, actual: dict, msg: str = None) -> None:
        """断言 actual 包含 expected 的所有键值对"""
        for key, value in expected.items():
            assert key in actual, f"Key '{key}' not found in actual dict"
            assert actual[key] == value, f"Expected {value} for key '{key}', got {actual[key]}"
    
    @staticmethod
    def assert_list_contains(expected, actual: list, msg: str = None) -> None:
        """断言 expected 在 actual 列表中"""
        assert expected in actual, f"{expected} not found in list"
    
    @staticmethod
    def assert_raises(expected_exception, callable_obj, *args, **kwargs) -> None:
        """断言抛出指定异常"""
        try:
            callable_obj(*args, **kwargs)
            raise AssertionError(f"Expected {expected_exception.__name__} to be raised")
        except expected_exception:
            pass


# ============================================
# 性能测试辅助
# ============================================

class PerformanceTestHelper:
    """性能测试辅助类"""
    
    @staticmethod
    async def measure_async_execution(coro) -> float:
        """
        测量异步函数执行时间
        
        Returns:
            执行时间（秒）
        """
        import time
        start_time = time.perf_counter()
        await coro
        return time.perf_counter() - start_time
    
    @staticmethod
    def measure_execution(func, *args, **kwargs) -> float:
        """
        测量函数执行时间
        
        Returns:
            执行时间（秒）
        """
        import time
        start_time = time.perf_counter()
        func(*args, **kwargs)
        return time.perf_counter() - start_time
    
    @staticmethod
    def assert_execution_time(
        actual_time: float,
        max_time: float,
        msg: str = None
    ) -> None:
        """
        断言执行时间不超过最大值
        
        Args:
            actual_time: 实际执行时间（秒）
            max_time: 最大允许时间（秒）
            msg: 错误消息
        """
        assert actual_time <= max_time, \
            msg or f"Execution time {actual_time}s exceeds maximum {max_time}s"


# ============================================
# 导出
# ============================================

__all__ = [
    # Fixtures
    "event_loop",
    "temp_dir",
    "mock_llm_response",
    "mock_agent_config",
    "mock_websocket",
    "mock_database",
    # Helper classes
    "AsyncTestHelper",
    "MockResponseBuilder",
    "TestDataManager",
    "MockLLMContext",
    "MockDatabaseContext",
    "AssertionHelper",
    "PerformanceTestHelper",
]
