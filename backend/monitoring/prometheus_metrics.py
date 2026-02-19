"""
Prometheus 指标收集模块
提供系统性能监控指标
"""

import time
import logging
from typing import Dict, Optional
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    CollectorRegistry,
    generate_latest,
    CONTENT_TYPE_LATEST
)
from fastapi import Response
from functools import wraps

logger = logging.getLogger(__name__)


# 创建自定义注册表
registry = CollectorRegistry()


# ========== HTTP 指标 ==========

# HTTP 请求总数
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status'],
    registry=registry
)

# HTTP 请求耗时
http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    registry=registry,
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0)
)

# HTTP 请求大小
http_request_size_bytes = Histogram(
    'http_request_size_bytes',
    'HTTP request size in bytes',
    ['method', 'endpoint'],
    registry=registry
)

# HTTP 响应大小
http_response_size_bytes = Histogram(
    'http_response_size_bytes',
    'HTTP response size in bytes',
    ['method', 'endpoint', 'status'],
    registry=registry
)


# ========== WebSocket 指标 ==========

# WebSocket 连接数
websocket_connections = Gauge(
    'websocket_connections',
    'Current WebSocket connections',
    ['project_id'],
    registry=registry
)

# WebSocket 消息总数
websocket_messages_total = Counter(
    'websocket_messages_total',
    'Total WebSocket messages',
    ['direction', 'message_type'],
    registry=registry
)

# WebSocket 消息延迟
websocket_message_latency = Histogram(
    'websocket_message_latency_seconds',
    'WebSocket message latency in seconds',
    ['message_type'],
    registry=registry
)


# ========== 项目指标 ==========

# 项目总数
projects_total = Gauge(
    'projects_total',
    'Total number of projects',
    ['status'],
    registry=registry
)

# 项目创建总数
projects_created_total = Counter(
    'projects_created_total',
    'Total projects created',
    registry=registry
)

# 项目完成总数
projects_completed_total = Counter(
    'projects_completed_total',
    'Total projects completed',
    registry=registry
)

# 项目失败总数
projects_failed_total = Counter(
    'projects_failed_total',
    'Total projects failed',
    registry=registry
)

# 项目执行时间
project_execution_duration = Histogram(
    'project_execution_duration_seconds',
    'Project execution duration in seconds',
    registry=registry,
    buckets=(10, 30, 60, 120, 300, 600, 1800, 3600)
)

# 项目进度
project_progress = Gauge(
    'project_progress',
    'Project progress',
    ['project_id', 'status'],
    registry=registry
)


# ========== Agent 指标 ==========

# Agent 任务数
agent_tasks_total = Counter(
    'agent_tasks_total',
    'Total agent tasks',
    ['agent_name', 'agent_role', 'status'],
    registry=registry
)

# Agent 任务执行时间
agent_task_duration = Histogram(
    'agent_task_duration_seconds',
    'Agent task duration in seconds',
    ['agent_name', 'agent_role'],
    registry=registry,
    buckets=(1, 5, 10, 30, 60, 120, 300, 600)
)

# Agent 任务失败数
agent_task_failures_total = Counter(
    'agent_task_failures_total',
    'Total agent task failures',
    ['agent_name', 'agent_role', 'error_type'],
    registry=registry
)

# Agent 消息队列大小
agent_message_queue_size = Gauge(
    'agent_message_queue_size',
    'Agent message queue size',
    ['agent_name'],
    registry=registry
)


# ========== 数据库指标 ==========

# 数据库查询次数
database_queries_total = Counter(
    'database_queries_total',
    'Total database queries',
    ['query_type', 'table'],
    registry=registry
)

# 数据库查询时间
database_query_duration = Histogram(
    'database_query_duration_seconds',
    'Database query duration in seconds',
    ['query_type', 'table'],
    registry=registry,
    buckets=(0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0)
)

# 数据库连接数
database_connections = Gauge(
    'database_connections',
    'Current database connections',
    ['state'],
    registry=registry
)

# 数据库事务次数
database_transactions_total = Counter(
    'database_transactions_total',
    'Total database transactions',
    ['status'],
    registry=registry
)


# ========== LLM 指标 ==========

# LLM 请求次数
llm_requests_total = Counter(
    'llm_requests_total',
    'Total LLM requests',
    ['model', 'provider'],
    registry=registry
)

# LLM 响应时间
llm_response_duration = Histogram(
    'llm_response_duration_seconds',
    'LLM response duration in seconds',
    ['model', 'provider'],
    registry=registry,
    buckets=(1, 5, 10, 20, 30, 60, 120, 300)
)

# LLM Token 使用量
llm_tokens_total = Counter(
    'llm_tokens_total',
    'Total LLM tokens used',
    ['model', 'provider', 'token_type'],
    registry=registry
)

# LLM 失败次数
llm_failures_total = Counter(
    'llm_failures_total',
    'Total LLM failures',
    ['model', 'provider', 'error_type'],
    registry=registry
)


# ========== 缓存指标 ==========

# 缓存命中次数
cache_hits_total = Counter(
    'cache_hits_total',
    'Total cache hits',
    ['cache_type'],
    registry=registry
)

# 缓存未命中次数
cache_misses_total = Counter(
    'cache_misses_total',
    'Total cache misses',
    ['cache_type'],
    registry=registry
)

# 缓存命中率
cache_hit_rate = Gauge(
    'cache_hit_rate',
    'Cache hit rate',
    ['cache_type'],
    registry=registry
)

# 缓存大小
cache_size = Gauge(
    'cache_size',
    'Cache size',
    ['cache_type'],
    registry=registry
)


# ========== 系统指标 ==========

# 系统CPU使用率
system_cpu_usage = Gauge(
    'system_cpu_usage_percent',
    'System CPU usage percentage',
    registry=registry
)

# 系统内存使用率
system_memory_usage = Gauge(
    'system_memory_usage_percent',
    'System memory usage percentage',
    registry=registry
)

# 系统磁盘使用率
system_disk_usage = Gauge(
    'system_disk_usage_percent',
    'System disk usage percentage',
    ['mount_point'],
    registry=registry
)

# 活跃连接数
active_connections = Gauge(
    'active_connections',
    'Active connections',
    ['connection_type'],
    registry=registry
)


# ========== 工具函数 ==========

def track_http_request(func):
    """跟踪HTTP请求的装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        # 获取请求信息
        request = args[0] if args and hasattr(args[0], 'method') else None

        if request:
            method = request.method
            endpoint = request.url.path
            start_time = time.time()

            try:
                response = await func(*args, **kwargs)
                status = response.status_code

                # 记录指标
                http_requests_total.labels(method=method, endpoint=endpoint, status=status).inc()
                http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(
                    time.time() - start_time
                )

                return response
            except Exception as e:
                http_requests_total.labels(method=method, endpoint=endpoint, status=500).inc()
                http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(
                    time.time() - start_time
                )
                raise
        else:
            return await func(*args, **kwargs)

    return wrapper


def track_project_execution(func):
    """跟踪项目执行的装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        project_id = kwargs.get('project_id')
        start_time = time.time()

        try:
            result = await func(*args, **kwargs)
            project_execution_duration.observe(time.time() - start_time)
            projects_completed_total.inc()
            return result
        except Exception as e:
            project_execution_duration.observe(time.time() - start_time)
            projects_failed_total.inc()
            raise

    return wrapper


def track_llm_request(func):
    """跟踪LLM请求的装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        model = kwargs.get('model', 'unknown')
        provider = kwargs.get('provider', 'unknown')
        start_time = time.time()

        try:
            result = await func(*args, **kwargs)

            # 估算token使用量
            tokens = kwargs.get('tokens', 0) or len(str(result)) // 4

            llm_requests_total.labels(model=model, provider=provider).inc()
            llm_response_duration.labels(model=model, provider=provider).observe(time.time() - start_time)
            llm_tokens_total.labels(model=model, provider=provider, token_type='total').inc(tokens)

            return result
        except Exception as e:
            error_type = type(e).__name__
            llm_failures_total.labels(model=model, provider=provider, error_type=error_type).inc()
            llm_requests_total.labels(model=model, provider=provider).inc()
            raise

    return wrapper


def update_cache_metrics(cache_type: str, hit: bool):
    """更新缓存指标"""
    if hit:
        cache_hits_total.labels(cache_type=cache_type).inc()
    else:
        cache_misses_total.labels(cache_type=cache_type).inc()

    # 计算命中率
    total_hits = cache_hits_total.labels(cache_type=cache_type)._value.get()
    total_misses = cache_misses_total.labels(cache_type=cache_type)._value.get()
    total = total_hits + total_misses

    if total > 0:
        hit_rate = total_hits / total
        cache_hit_rate.labels(cache_type=cache_type).set(hit_rate)


def update_system_metrics():
    """更新系统指标"""
    try:
        import psutil

        # CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        system_cpu_usage.set(cpu_percent)

        # 内存使用率
        memory = psutil.virtual_memory()
        system_memory_usage.set(memory.percent)

        # 磁盘使用率
        for partition in psutil.disk_partitions():
            try:
                disk = psutil.disk_usage(partition.mountpoint)
                system_disk_usage.labels(mount_point=partition.mountpoint).set(
                    disk.percent
                )
            except:
                pass

    except ImportError:
        logger.warning("[Prometheus] psutil 未安装，系统指标不可用")
    except Exception as e:
        logger.error(f"[Prometheus] 更新系统指标失败: {e}")


def get_metrics() -> Response:
    """获取 Prometheus 指标"""
    # 更新系统指标
    update_system_metrics()

    metrics_data = generate_latest(registry)
    return Response(
        content=metrics_data,
        media_type=CONTENT_TYPE_LATEST
    )


def reset_metrics():
    """重置所有指标"""
    for collector in registry.collect():
        try:
            registry.unregister(collector)
        except:
            pass
    logger.info("[Prometheus] 所有指标已重置")
