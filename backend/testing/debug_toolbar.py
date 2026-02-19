
"""
调试工具栏
提供开发时的调试和监控功能
"""

import time
import json
import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict, deque
from functools import wraps

logger = logging.getLogger(__name__)


# ============================================
# 调试事件
# ============================================

@dataclass
class DebugEvent:
    """调试事件"""
    event_type: str
    timestamp: float
    data: Dict = field(default_factory=dict)
    duration: float = 0
    caller: str = ""
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "type": self.event_type,
            "timestamp": self.timestamp,
            "datetime": datetime.fromtimestamp(self.timestamp).isoformat(),
            "data": self.data,
            "duration": self.duration,
            "caller": self.caller
        }


# ============================================
# 性能追踪器
# ============================================

class PerformanceTracker:
    """性能追踪器"""
    
    def __init__(self, max_events: int = 1000):
        self.events: deque = deque(maxlen=max_events)
        self.active_calls: Dict[str, float] = {}
        self.call_counts: defaultdict = defaultdict(int)
        self.call_times: defaultdict = defaultdict(list)
    
    def start_call(self, call_name: str, caller: str = "") -> None:
        """开始追踪调用"""
        self.active_calls[call_name] = time.perf_counter()
    
    def end_call(self, call_name: str, data: Dict = None) -> float:
        """结束追踪调用"""
        if call_name not in self.active_calls:
            return 0
        
        start_time = self.active_calls.pop(call_name)
        duration = time.perf_counter() - start_time
        
        # 记录事件
        event = DebugEvent(
            event_type="performance",
            timestamp=time.time(),
            data={"call": call_name, "details": data or {}},
            duration=duration
        )
        self.events.append(event)
        
        # 更新统计
        self.call_counts[call_name] += 1
        self.call_times[call_name].append(duration)
        
        return duration
    
    def get_call_stats(self, call_name: str) -> Dict:
        """获取调用统计"""
        if call_name not in self.call_counts:
            return {}
        
        times = self.call_times[call_name]
        return {
            "call_name": call_name,
            "count": self.call_counts[call_name],
            "total_time": sum(times),
            "avg_time": sum(times) / len(times),
            "min_time": min(times),
            "max_time": max(times),
            "last_time": times[-1]
        }
    
    def get_all_stats(self) -> Dict[str, Dict]:
        """获取所有统计"""
        return {
            name: self.get_call_stats(name)
            for name in self.call_counts.keys()
        }
    
    def get_recent_events(self, limit: int = 100) -> List[Dict]:
        """获取最近事件"""
        return [e.to_dict() for e in list(self.events)[-limit:]]
    
    def clear(self) -> None:
        """清空数据"""
        self.events.clear()
        self.active_calls.clear()
        self.call_counts.clear()
        self.call_times.clear()


# ============================================
# LLM 调用追踪器
# ============================================

class LLMCallTracker:
    """LLM 调用追踪器"""
    
    def __init__(self, max_calls: int = 500):
        self.calls: deque = deque(maxlen=max_calls)
        self.total_calls = 0
        self.total_tokens = 0
        self.total_cost = 0.0
    
    def record_call(
        self,
        model: str,
        messages: List[Dict],
        response: Dict,
        duration: float,
        error: Optional[str] = None
    ) -> None:
        """记录 LLM 调用"""
        self.total_calls += 1
        
        # 提取 token 信息
        usage = response.get("usage", {})
        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage.get("completion_tokens", 0)
        total_tokens = usage.get("total_tokens", 0)
        
        self.total_tokens += total_tokens
        
        # 计算成本（简单估算）
        cost = self._estimate_cost(model, total_tokens)
        self.total_cost += cost
        
        # 记录调用
        call = {
            "id": self.total_calls,
            "model": model,
            "timestamp": time.time(),
            "duration": duration,
            "messages": [
                {"role": m.get("role"), "content_length": len(m.get("content", ""))}
                for m in messages
            ],
            "response": {
                "content_length": len(response.get("choices", [{}])[0].get("message", {}).get("content", "")),
                "finish_reason": response.get("choices", [{}])[0].get("finish_reason")
            },
            "usage": usage,
            "cost": cost,
            "error": error
        }
        
        self.calls.append(call)
    
    def _estimate_cost(self, model: str, tokens: int) -> float:
        """估算成本"""
        # 简单定价（实际应根据最新 API 定价）
        pricing = {
            "gpt-4": 0.03 / 1000,
            "gpt-4-turbo": 0.01 / 1000,
            "gpt-3.5-turbo": 0.002 / 1000,
        }
        rate = pricing.get(model, 0.01 / 1000)
        return tokens * rate
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "total_calls": self.total_calls,
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "avg_cost_per_call": self.total_cost / self.total_calls if self.total_calls > 0 else 0,
            "avg_tokens_per_call": self.total_tokens / self.total_calls if self.total_calls > 0 else 0,
            "calls_by_model": self._get_calls_by_model(),
            "recent_calls": list(self.calls)[-10:]
        }
    
    def _get_calls_by_model(self) -> Dict[str, int]:
        """按模型统计调用次数"""
        counts = defaultdict(int)
        for call in self.calls:
            counts[call["model"]] += 1
        return dict(counts)
    
    def clear(self) -> None:
        """清空数据"""
        self.calls.clear()
        self.total_calls = 0
        self.total_tokens = 0
        self.total_cost = 0.0


# ============================================
# Agent 状态追踪器
# ============================================

class AgentStateTracker:
    """Agent 状态追踪器"""
    
    def __init__(self, max_states: int = 200):
        self.states: Dict[str, deque] = {}
        self.max_states = max_states
    
    def update_state(
        self,
        agent_id: str,
        state: str,
        data: Dict = None
    ) -> None:
        """更新 Agent 状态"""
        if agent_id not in self.states:
            self.states[agent_id] = deque(maxlen=self.max_states)
        
        self.states[agent_id].append({
            "timestamp": time.time(),
            "state": state,
            "data": data or {}
        })
    
    def get_agent_history(self, agent_id: str) -> List[Dict]:
        """获取 Agent 历史状态"""
        return list(self.states.get(agent_id, []))
    
    def get_current_states(self) -> Dict[str, str]:
        """获取所有 Agent 当前状态"""
        current = {}
        for agent_id, states in self.states.items():
            if states:
                current[agent_id] = states[-1]["state"]
        return current
    
    def clear_agent(self, agent_id: str) -> None:
        """清除 Agent 数据"""
        if agent_id in self.states:
            del self.states[agent_id]
    
    def clear_all(self) -> None:
        """清除所有数据"""
        self.states.clear()


# ============================================
# 调试工具栏
# ============================================

class DebugToolbar:
    """
    调试工具栏主类
    
    功能：
    1. 性能追踪
    2. LLM 调用追踪
    3. Agent 状态追踪
    4. 日志收集
    5. 实时监控
    """
    
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.performance = PerformanceTracker()
        self.llm_calls = LLMCallTracker()
        self.agent_states = AgentStateTracker()
        self.logs: deque = deque(maxlen=1000)
        self.start_time = time.time()
        
        # 配置日志收集
        if enabled:
            self._setup_log_handler()
    
    def _setup_log_handler(self):
        """设置日志处理器"""
        class DebugLogHandler(logging.Handler):
            def __init__(self, toolbar):
                super().__init__()
                self.toolbar = toolbar
            
            def emit(self, record):
                self.toolbar.logs.append({
                    "timestamp": time.time(),
                    "level": record.levelname,
                    "logger": record.name,
                    "message": record.getMessage(),
                    "module": record.module,
                    "line": record.lineno
                })
        
        handler = DebugLogHandler(self)
        handler.setLevel(logging.DEBUG)
        
        # 添加到根日志记录器
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
    
    def track_performance(self, call_name: str):
        """性能追踪装饰器"""
        def decorator(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                self.performance.start_call(call_name, func.__name__)
                try:
                    result = await func(*args, **kwargs)
                    self.performance.end_call(call_name)
                    return result
                except Exception as e:
                    self.performance.end_call(call_name, {"error": str(e)})
                    raise
            
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                self.performance.start_call(call_name, func.__name__)
                try:
                    result = func(*args, **kwargs)
                    self.performance.end_call(call_name)
                    return result
                except Exception as e:
                    self.performance.end_call(call_name, {"error": str(e)})
                    raise
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    def track_llm_call(
        self,
        model: str,
        messages: List[Dict],
        response: Dict,
        duration: float,
        error: Optional[str] = None
    ) -> None:
        """记录 LLM 调用"""
        if self.enabled:
            self.llm_calls.record_call(model, messages, response, duration, error)
    
    def track_agent_state(
        self,
        agent_id: str,
        state: str,
        data: Dict = None
    ) -> None:
        """记录 Agent 状态"""
        if self.enabled:
            self.agent_states.update_state(agent_id, state, data)
    
    def get_dashboard(self) -> Dict:
        """获取调试仪表板数据"""
        uptime = time.time() - self.start_time
        
        return {
            "enabled": self.enabled,
            "uptime": uptime,
            "uptime_formatted": self._format_uptime(uptime),
            "performance": {
                "stats": self.performance.get_all_stats(),
                "recent_events": self.performance.get_recent_events(20)
            },
            "llm_calls": self.llm_calls.get_stats(),
            "agent_states": {
                "current": self.agent_states.get_current_states(),
                "history": {
                    agent_id: self.agent_states.get_agent_history(agent_id)[-5:]
                    for agent_id in self.agent_states.states.keys()
                }
            },
            "logs": list(self.logs)[-50:]
        }
    
    def _format_uptime(self, seconds: float) -> str:
        """格式化运行时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"
    
    def export_data(self) -> Dict:
        """导出调试数据"""
        return {
            "export_time": datetime.now().isoformat(),
            "dashboard": self.get_dashboard(),
            "performance": {
                "all_stats": self.performance.get_all_stats(),
                "all_events": [e.to_dict() for e in self.performance.events]
            },
            "llm_calls": list(self.llm_calls.calls),
            "agent_states": {
                agent_id: list(states)
                for agent_id, states in self.agent_states.states.items()
            },
            "logs": list(self.logs)
        }
    
    def clear_all(self) -> None:
        """清空所有数据"""
        self.performance.clear()
        self.llm_calls.clear()
        self.agent_states.clear_all()
        self.logs.clear()
        self.start_time = time.time()


# ============================================
# 全局实例
# ============================================

_global_debug_toolbar: Optional[DebugToolbar] = None


def get_debug_toolbar() -> DebugToolbar:
    """获取全局调试工具栏实例"""
    global _global_debug_toolbar
    if _global_debug_toolbar is None:
        _global_debug_toolbar = DebugToolbar(enabled=True)
    return _global_debug_toolbar


def enable_debug_toolbar(enabled: bool = True) -> None:
    """启用/禁用调试工具栏"""
    toolbar = get_debug_toolbar()
    toolbar.enabled = enabled
    if not enabled:
        toolbar.clear_all()


# ============================================
# 便捷装饰器
# ============================================

def debug_track_performance(call_name: str = None):
    """性能追踪便捷装饰器"""
    def decorator(func):
        name = call_name or func.__name__
        toolbar = get_debug_toolbar()
        return toolbar.track_performance(name)(func)
    return decorator


def debug_track_llm(model: str = "gpt-4"):
    """LLM 调用追踪便捷装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            toolbar = get_debug_toolbar()
            start_time = time.perf_counter()
            error = None
            response = None
            
            try:
                # 假设第一个参数是 messages
                messages = args[0] if args else kwargs.get('messages', [])
                result = await func(*args, **kwargs)
                
                # 尝试提取响应
                if isinstance(result, dict):
                    response = result
                elif hasattr(result, 'model_dump'):
                    response = result.model_dump()
                
                return result
            except Exception as e:
                error = str(e)
                raise
            finally:
                duration = time.perf_counter() - start_time
                toolbar.track_llm_call(model, messages, response or {}, duration, error)
        
        return wrapper
    return decorator


# ============================================
# 导出
# ============================================

__all__ = [
    "DebugEvent",
    "PerformanceTracker",
    "LLMCallTracker",
    "AgentStateTracker",
    "DebugToolbar",
    "get_debug_toolbar",
    "enable_debug_toolbar",
    "debug_track_performance",
    "debug_track_llm",
]
