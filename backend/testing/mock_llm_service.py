"""
Mock LLM 服务
用于测试和开发，模拟真实的 LLM API 响应
"""

import asyncio
import json
import time
import logging
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from collections import deque
import random
import hashlib

logger = logging.getLogger(__name__)


# ============================================
# 响应模式
# ============================================

class ResponseMode(Enum):
    """响应模式"""
    FIXED = "fixed"           # 固定响应
    SEQUENTIAL = "sequential" # 按顺序返回
    RANDOM = "random"          # 随机响应
    FUNCTION = "function"      # 函数生成
    ERROR = "error"            # 模拟错误
    DELAY = "delay"           # 延迟响应


@dataclass
class MockResponse:
    """Mock 响应"""
    content: str
    model: str = "gpt-4"
    finish_reason: str = "stop"
    prompt_tokens: int = 100
    completion_tokens: int = 50
    delay_ms: int = 0


@dataclass
class MockError:
    """Mock 错误"""
    error_type: str = "api_error"
    message: str = "Mock error"
    status_code: int = 500
    retryable: bool = True


# ============================================
# Mock LLM 服务
# ============================================

class MockLLMService:
    """
    Mock LLM 服务
    
    功能：
    1. 提供固定/顺序/随机/函数生成的响应
    2. 模拟错误和延迟
    3. 记录所有请求
    4. 支持多模型
    5. 支持流式响应
    """
    
    def __init__(
        self,
        mode: ResponseMode = ResponseMode.FIXED,
        responses: List[MockResponse] = None,
        errors: List[MockError] = None,
        default_response: str = "Mock response",
        random_responses: List[str] = None
    ):
        self.mode = mode
        self.responses = responses or []
        self.errors = errors or []
        self.default_response = default_response
        self.random_responses = random_responses or [
            "This is a mock response 1",
            "This is a mock response 2",
            "This is a mock response 3"
        ]
        self.response_function: Optional[Callable] = None
        
        self.request_history: List[Dict] = []
        self.call_count = 0
        self.error_count = 0
        self.response_index = 0
        
        # 模拟延迟范围（毫秒）
        self.min_delay_ms = 0
        self.max_delay_ms = 100
    
    def set_delay_range(self, min_ms: int, max_ms: int) -> None:
        """设置延迟范围"""
        self.min_delay_ms = min_ms
        self.max_delay_ms = max_ms
    
    def set_response_function(self, func: Callable) -> None:
        """设置响应生成函数"""
        self.response_function = func
    
    async def call(
        self,
        messages: List[Dict],
        model: str = "gpt-4",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
        **kwargs
    ) -> Dict:
        """
        模拟 LLM API 调用
        
        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            stream: 是否流式响应
            **kwargs: 其他参数
            
        Returns:
            响应字典
        """
        self.call_count += 1
        
        # 记录请求
        request = {
            "messages": messages,
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            "timestamp": time.time(),
            "call_number": self.call_count
        }
        self.request_history.append(request)
        
        # 模拟延迟
        delay = self._calculate_delay()
        if delay > 0:
            await asyncio.sleep(delay / 1000)
        
        # 检查是否应该返回错误
        if self._should_return_error():
            return self._create_error_response()
        
        # 生成响应
        response = self._generate_response(messages, model)
        
        # 如果需要流式响应，返回特殊的流式响应
        if stream:
            return self._create_streaming_response(response)
        
        return response
    
    def _calculate_delay(self) -> int:
        """计算延迟"""
        if self.min_delay_ms == self.max_delay_ms:
            return self.min_delay_ms
        return random.randint(self.min_delay_ms, self.max_delay_ms)
    
    def _should_return_error(self) -> bool:
        """判断是否应该返回错误"""
        if not self.errors:
            return False
        
        # 按概率返回错误
        error_rate = len(self.errors) / (len(self.errors) + len(self.responses) + 1)
        return random.random() < error_rate
    
    def _create_error_response(self) -> Dict:
        """创建错误响应"""
        self.error_count += 1
        error = self.errors[min(self.error_count - 1, len(self.errors) - 1)]
        
        return {
            "error": {
                "type": error.error_type,
                "message": error.message,
                "code": error.status_code
            }
        }
    
    def _generate_response(self, messages: List[Dict], model: str) -> Dict:
        """生成响应"""
        content = ""
        
        if self.mode == ResponseMode.FIXED:
            content = self.default_response
        
        elif self.mode == ResponseMode.SEQUENTIAL:
            if self.response_index < len(self.responses):
                mock_resp = self.responses[self.response_index]
                content = mock_resp.content
                self.response_index += 1
            else:
                content = self.default_response
        
        elif self.mode == ResponseMode.RANDOM:
            content = random.choice(self.random_responses)
        
        elif self.mode == ResponseMode.FUNCTION and self.response_function:
            content = self.response_function(messages)
        
        # 创建响应
        return self._create_response_dict(content, model)
    
    def _create_response_dict(self, content: str, model: str) -> Dict:
        """创建响应字典"""
        prompt_tokens = sum(len(m.get("content", "")) for m in self.request_history[-1]["messages"]) // 4
        completion_tokens = len(content) // 4
        
        return {
            "id": f"chatcmpl-{self.call_count}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": content
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            }
        }
    
    def _create_streaming_response(self, response: Dict) -> Dict:
        """创建流式响应"""
        return {
            **response,
            "stream": True,
            "chunks": [response["choices"][0]["message"]["content"]]
        }
    
    def get_request_history(self) -> List[Dict]:
        """获取请求历史"""
        return self.request_history.copy()
    
    def reset(self) -> None:
        """重置状态"""
        self.request_history.clear()
        self.call_count = 0
        self.error_count = 0
        self.response_index = 0
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        return {
            "total_calls": self.call_count,
            "total_errors": self.error_count,
            "success_rate": (self.call_count - self.error_count) / self.call_count if self.call_count > 0 else 0,
            "requests": self.request_history
        }


# ============================================
# 预定义场景
# ============================================

class MockLLMScenarios:
    """预定义的 Mock LLM 场景"""
    
    @staticmethod
    def create_success_scenario(responses: List[str]) -> MockLLMService:
        """创建成功场景"""
        mock_responses = [
            MockResponse(content=resp)
            for resp in responses
        ]
        return MockLLMService(
            mode=ResponseMode.SEQUENTIAL,
            responses=mock_responses
        )
    
    @staticmethod
    def create_error_scenario(
        error_type: str = "rate_limit_exceeded",
        error_message: str = "Rate limit exceeded"
    ) -> MockLLMService:
        """创建错误场景"""
        return MockLLMService(
            mode=ResponseMode.ERROR,
            errors=[MockError(error_type=error_type, message=error_message)]
        )
    
    @staticmethod
    def create_reliable_scenario(
        responses: List[str],
        delay_ms: int = 50
    ) -> MockLLMService:
        """创建可靠场景（固定延迟）"""
        mock_responses = [
            MockResponse(content=resp, delay_ms=delay_ms)
            for resp in responses
        ]
        service = MockLLMService(
            mode=ResponseMode.SEQUENTIAL,
            responses=mock_responses
        )
        service.set_delay_range(delay_ms, delay_ms)
        return service
    
    @staticmethod
    def create_flaky_scenario(
        success_rate: float = 0.7,
        responses: List[str] = None
    ) -> MockLLMService:
        """创建不稳定场景（随机成功/失败）"""
        responses = responses or ["Success response"]
        
        # 根据成功率计算错误数量
        total_requests = 100
        error_count = int(total_requests * (1 - success_rate))
        
        errors = [
            MockError(
                error_type=random.choice(["timeout", "rate_limit", "api_error"]),
                message="Random error"
            )
            for _ in range(error_count)
        ]
        
        mock_responses = [
            MockResponse(content=random.choice(responses))
            for _ in range(total_requests - error_count)
        ]
        
        # 交错排列成功和失败
        all_responses = []
        success_iter = iter(mock_responses)
        error_iter = iter(errors)
        
        for _ in range(total_requests):
            if random.random() < success_rate:
                try:
                    all_responses.append(next(success_iter))
                except StopIteration:
                    all_responses.append(MockResponse(content="Default"))
            else:
                try:
                    all_responses.append(next(error_iter))
                except StopIteration:
                    all_responses.append(MockResponse(content="Default"))
        
        # 将错误转换为响应（特殊处理）
        service = MockLLMService(
            mode=ResponseMode.SEQUENTIAL,
            responses=all_responses
        )
        service.errors = errors
        
        return service
    
    @staticmethod
    def create_function_scenario(
        response_func: Callable
    ) -> MockLLMService:
        """创建函数生成场景"""
        service = MockLLMService(mode=ResponseMode.FUNCTION)
        service.set_response_function(response_func)
        return service


# ============================================
# 上下文管理器
# ============================================

class MockLLMContext:
    """Mock LLM 上下文管理器"""
    
    def __init__(self, mock_service: MockLLMService):
        self.mock_service = mock_service
        self.original_call = None
        self.patchers = []
    
    def __enter__(self):
        """进入上下文"""
        # Patch 各个可能的 LLM 调用位置
        from unittest.mock import patch
        
        # 这里需要根据实际项目调整
        patchers = [
            patch('backend.agents.base_agent.call_llm', self.mock_service.call),
            patch('backend.llm.client.call_llm', self.mock_service.call),
        ]
        
        for p in patchers:
            p.start()
            self.patchers.append(p)
        
        return self.mock_service
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文"""
        for p in self.patchers:
            p.stop()


# ============================================
# 装饰器
# ============================================

def mock_llm(
    mode: ResponseMode = ResponseMode.FIXED,
    responses: List[str] = None,
    **kwargs
):
    """
    Mock LLM 装饰器
    
    用法:
        @mock_llm(responses=["Response 1", "Response 2"])
        async def test_function():
            # 测试代码
            pass
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            mock_responses = [
                MockResponse(content=resp)
                for resp in (responses or ["Mock response"])
            ]
            
            service = MockLLMService(
                mode=mode,
                responses=mock_responses,
                **kwargs
            )
            
            with MockLLMContext(service):
                return await func(*args, **kwargs)
        
        return wrapper
    return decorator


# ============================================
# 导出
# ============================================

__all__ = [
    "ResponseMode",
    "MockResponse",
    "MockError",
    "MockLLMService",
    "MockLLMScenarios",
    "MockLLMContext",
    "mock_llm",
]
