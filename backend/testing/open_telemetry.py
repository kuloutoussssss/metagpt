"""
OpenTelemetry 集成
分布式追踪和监控
"""

import logging
from typing import Dict, List, Optional, Any
from contextlib import contextmanager, asynccontextmanager
from functools import wraps
import time

logger = logging.getLogger(__name__)

# ============================================
# OpenTelemetry 配置
# ============================================

try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.resources import Resource, SERVICE_NAME
    from opentelemetry.exporter.jaeger.thrift import JaegerExporter
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
    from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
    
    OTEL_AVAILABLE = True
except ImportError:
    OTEL_AVAILABLE = False
    logger.warning("OpenTelemetry not installed. Install with: pip install opentelemetry-api opentelemetry-sdk opentelemetry-exporter-jaeger opentelemetry-instrumentation-fastapi")


class OpenTelemetryConfig:
    """OpenTelemetry 配置类"""
    
    def __init__(
        self,
        service_name: str = "metagpt",
        service_version: str = "1.0.0",
        environment: str = "development",
        jaeger_host: str = "localhost",
        jaeger_port: int = 6831,
        otlp_endpoint: str = None
    ):
        self.service_name = service_name
        self.service_version = service_version
        self.environment = environment
        self.jaeger_host = jaeger_host
        self.jaeger_port = jaeger_port
        self.otlp_endpoint = otlp_endpoint
        
        self.tracer: Optional[trace.Tracer] = None
        self.enabled = False
    
    def setup(self) -> None:
        """设置 OpenTelemetry"""
        if not OTEL_AVAILABLE:
            logger.warning("OpenTelemetry not available")
            return
        
        try:
            # 创建资源
            resource = Resource.create({
                SERVICE_NAME: self.service_name,
                "service.version": self.service_version,
                "deployment.environment": self.environment
            })
            
            # 创建 TracerProvider
            provider = TracerProvider(resource=resource)
            trace.set_tracer_provider(provider)
            
            # 添加导出器
            if self.otlp_endpoint:
                # OTLP 导出器（兼容多种后端）
                otlp_exporter = OTLPSpanExporter(
                    endpoint=self.otlp_endpoint,
                    insecure=True
                )
                provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
                logger.info(f"OpenTelemetry OTLP exporter configured: {self.otlp_endpoint}")
            else:
                # Jaeger 导出器
                jaeger_exporter = JaegerExporter(
                    agent_host_name=self.jaeger_host,
                    agent_port=self.jaeger_port
                )
                provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
                logger.info(f"OpenTelemetry Jaeger exporter configured: {self.jaeger_host}:{self.jaeger_port}")
            
            # 获取 tracer
            self.tracer = trace.get_tracer(__name__)
            self.enabled = True
            
            logger.info("OpenTelemetry setup completed")
            
        except Exception as e:
            logger.error(f"Failed to setup OpenTelemetry: {e}")
            self.enabled = False
    
    def instrument_fastapi(self, app) -> None:
        """Instrument FastAPI 应用"""
        if not OTEL_AVAILABLE or not self.enabled:
            return
        
        try:
            FastAPIInstrumentor.instrument_app(app)
            logger.info("FastAPI instrumented with OpenTelemetry")
        except Exception as e:
            logger.error(f"Failed to instrument FastAPI: {e}")
    
    def instrument_httpx(self) -> None:
        """Instrument HTTPX 客户端"""
        if not OTEL_AVAILABLE or not self.enabled:
            return
        
        try:
            HTTPXClientInstrumentor().instrument()
            logger.info("HTTPX instrumented with OpenTelemetry")
        except Exception as e:
            logger.error(f"Failed to instrument HTTPX: {e}")
    
    def instrument_asyncpg(self) -> None:
        """Instrument AsyncPG 数据库"""
        if not OTEL_AVAILABLE or not self.enabled:
            return
        
        try:
            AsyncPGInstrumentor().instrument()
            logger.info("AsyncPG instrumented with OpenTelemetry")
        except Exception as e:
            logger.error(f"Failed to instrument AsyncPG: {e}")


# ============================================
# 追踪工具
# ============================================

class TraceHelper:
    """追踪辅助类"""
    
    _config: Optional[OpenTelemetryConfig] = None
    
    @classmethod
    def set_config(cls, config: OpenTelemetryConfig) -> None:
        """设置配置"""
        cls._config = config
    
    @classmethod
    def get_tracer(cls) -> Optional[trace.Tracer]:
        """获取 tracer"""
        if cls._config and cls._config.enabled:
            return cls._config.tracer
        return None
    
    @classmethod
    @contextmanager
    def trace_span(cls, name: str, attributes: Dict = None):
        """追踪同步操作"""
        tracer = cls.get_tracer()
        if tracer is None:
            yield None
            return
        
        with tracer.start_as_current_span(name) as span:
            if attributes:
                for key, value in attributes.items():
                    span.set_attribute(key, str(value))
            yield span
    
    @classmethod
    @asynccontextmanager
    async def trace_span_async(cls, name: str, attributes: Dict = None):
        """追踪异步操作"""
        tracer = cls.get_tracer()
        if tracer is None:
            yield None
            return
        
        with tracer.start_as_current_span(name) as span:
            if attributes:
                for key, value in attributes.items():
                    span.set_attribute(key, str(value))
            yield span
    
    @classmethod
    def record_exception(cls, exception: Exception, attributes: Dict = None) -> None:
        """记录异常"""
        tracer = cls.get_tracer()
        if tracer is None:
            return
        
        current_span = trace.get_current_span()
        if current_span.is_recording():
            current_span.record_exception(exception)
            if attributes:
                for key, value in attributes.items():
                    current_span.set_attribute(key, str(value))
    
    @classmethod
    def set_attribute(cls, key: str, value: Any) -> None:
        """设置属性"""
        tracer = cls.get_tracer()
        if tracer is None:
            return
        
        current_span = trace.get_current_span()
        if current_span.is_recording():
            current_span.set_attribute(key, str(value))
    
    @classmethod
    def add_event(cls, name: str, attributes: Dict = None) -> None:
        """添加事件"""
        tracer = cls.get_tracer()
        if tracer is None:
            return
        
        current_span = trace.get_current_span()
        if current_span.is_recording():
            current_span.add_event(name, attributes or {})


# ============================================
# 装饰器
# ============================================

def traced(operation_name: str = None):
    """
    追踪装饰器
    
    用法:
        @traced("agent.execute")
        async def execute_task(self, task_id: str):
            # 代码
            pass
    """
    def decorator(func):
        name = operation_name or f"{func.__module__}.{func.__name__}"
        
        if hasattr(func, '__call__'):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                with TraceHelper.trace_span(name) as span:
                    if span:
                        # 添加参数信息（避免敏感数据）
                        safe_kwargs = {k: v for k, v in kwargs.items() 
                                    if not any(s in k.lower() for s in ['password', 'token', 'secret', 'key'])}
                        if safe_kwargs:
                            span.set_attribute("function.args", str(safe_kwargs))
                    
                    try:
                        result = await func(*args, **kwargs)
                        if span:
                            span.set_attribute("function.success", True)
                        return result
                    except Exception as e:
                        TraceHelper.record_exception(e)
                        raise
            
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                with TraceHelper.trace_span(name) as span:
                    if span:
                        safe_kwargs = {k: v for k, v in kwargs.items() 
                                    if not any(s in k.lower() for s in ['password', 'token', 'secret', 'key'])}
                        if safe_kwargs:
                            span.set_attribute("function.args", str(safe_kwargs))
                    
                    try:
                        result = func(*args, **kwargs)
                        if span:
                            span.set_attribute("function.success", True)
                        return result
                    except Exception as e:
                        TraceHelper.record_exception(e)
                        raise
            
            return async_wrapper if hasattr(func, '__await__') or hasattr(func, '__anext__') else sync_wrapper
        
        return func
    
    return decorator


def traced_llm_call(model: str = "gpt-4"):
    """
    LLM调用追踪装饰器
    
    用法:
        @traced_llm_call("gpt-4")
        async def call_llm(messages: List[Dict]):
            # 代码
            pass
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            with TraceHelper.trace_span("llm.call", {
                "llm.model": model,
                "llm.provider": "openai"
            }) as span:
                try:
                    start_time = time.time()
                    result = await func(*args, **kwargs)
                    duration = time.time() - start_time
                    
                    if span:
                        span.set_attribute("llm.duration_ms", duration * 1000)
                        
                        # 提取使用信息
                        if isinstance(result, dict):
                            usage = result.get("usage", {})
                            span.set_attribute("llm.prompt_tokens", usage.get("prompt_tokens", 0))
                            span.set_attribute("llm.completion_tokens", usage.get("completion_tokens", 0))
                            span.set_attribute("llm.total_tokens", usage.get("total_tokens", 0))
                    
                    return result
                except Exception as e:
                    if span:
                        span.set_attribute("llm.error", str(e))
                    TraceHelper.record_exception(e, {"llm.model": model})
                    raise
        
        return wrapper
    return decorator


# ============================================
# Agent 追踪工具
# ============================================

class AgentTraceHelper:
    """Agent 追踪辅助"""
    
    @classmethod
    @contextmanager
    def trace_agent(cls, agent_id: str, operation: str, attributes: Dict = None):
        """追踪 Agent 操作"""
        attrs = {
            "agent.id": agent_id,
            "agent.operation": operation,
            **(attributes or {})
        }
        with TraceHelper.trace_span("agent.operation", attrs) as span:
            yield span
    
    @classmethod
    @asynccontextmanager
    async def trace_agent_async(cls, agent_id: str, operation: str, attributes: Dict = None):
        """追踪 Agent 异步操作"""
        attrs = {
            "agent.id": agent_id,
            "agent.operation": operation,
            **(attributes or {})
        }
        with TraceHelper.trace_span("agent.operation", attrs) as span:
            yield span
    
    @classmethod
    def trace_task(cls, agent_id: str, task_id: str, task_type: str):
        """追踪任务执行"""
        return cls.trace_agent(
            agent_id=agent_id,
            operation="task.execute",
            attributes={
                "task.id": task_id,
                "task.type": task_type
            }
        )
    
    @classmethod
    def trace_workflow(cls, agent_id: str, workflow_name: str, step_count: int):
        """追踪工作流执行"""
        return cls.trace_agent(
            agent_id=agent_id,
            operation="workflow.execute",
            attributes={
                "workflow.name": workflow_name,
                "workflow.steps": step_count
            }
        )


# ============================================
# 全局实例
# ============================================

_global_config: Optional[OpenTelemetryConfig] = None


def setup_opentelemetry(
    service_name: str = "metagpt",
    service_version: str = "1.0.0",
    environment: str = "development",
    jaeger_host: str = "localhost",
    jaeger_port: int = 6831,
    otlp_endpoint: str = None,
    instrument_app: Any = None
) -> OpenTelemetryConfig:
    """
    设置 OpenTelemetry
    
    Args:
        service_name: 服务名称
        service_version: 服务版本
        environment: 环境
        jaeger_host: Jaeger 主机
        jaeger_port: Jaeger 端口
        otlp_endpoint: OTLP 端点（可选）
        instrument_app: FastAPI 应用（可选）
    
    Returns:
        OpenTelemetryConfig 实例
    """
    global _global_config
    
    _global_config = OpenTelemetryConfig(
        service_name=service_name,
        service_version=service_version,
        environment=environment,
        jaeger_host=jaeger_host,
        jaeger_port=jaeger_port,
        otlp_endpoint=otlp_endpoint
    )
    
    _global_config.setup()
    TraceHelper.set_config(_global_config)
    
    # 自动 instrument
    if instrument_app:
        _global_config.instrument_fastapi(instrument_app)
    
    _global_config.instrument_httpx()
    _global_config.instrument_asyncpg()
    
    return _global_config


def get_opentelemetry_config() -> Optional[OpenTelemetryConfig]:
    """获取 OpenTelemetry 配置"""
    return _global_config


# ============================================
# 导出
# ============================================

__all__ = [
    "OpenTelemetryConfig",
    "TraceHelper",
    "AgentTraceHelper",
    "traced",
    "traced_llm_call",
    "setup_opentelemetry",
    "get_opentelemetry_config",
]
