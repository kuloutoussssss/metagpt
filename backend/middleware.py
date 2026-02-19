"""
中间件模块
提供速率限制、安全头、请求日志等中间件
"""
from fastapi import Request, Response
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time
import logging
from typing import Callable
from security import (
    ip_filter,
    get_security_headers,
    validate_request_size
)
from config import config


logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware:
    """安全响应头中间件"""

    async def __call__(self, request: Request, call_next: Callable) -> Response:
        """添加安全响应头"""
        response = await call_next(request)

        # 添加安全头
        headers = get_security_headers()
        for header_name, header_value in headers.items():
            response.headers[header_name] = header_value

        return response


class RateLimitMiddleware:
    """速率限制中间件"""

    def __init__(self, max_requests: int = 100, time_window: int = 60, per_ip: int = 10):
        self.max_requests = max_requests  # 总请求数限制
        self.time_window = time_window  # 时间窗口（秒）
        self.per_ip = per_ip  # 单IP限制
        self.requests = {}  # 总请求记录: {ip: [(timestamp, count), ...]}
        self.ip_requests = {}  # IP请求记录: {ip: [timestamp, ...]}

    def _cleanup_old_requests(self, current_time: float):
        """清理过期的请求记录"""
        cutoff_time = current_time - self.time_window

        # 清理总请求记录
        for ip in list(self.requests.keys()):
            self.requests[ip] = [
                (ts, count) for ts, count in self.requests[ip]
                if ts > cutoff_time
            ]
            if not self.requests[ip]:
                del self.requests[ip]

        # 清理IP请求记录
        for ip in list(self.ip_requests.keys()):
            self.ip_requests[ip] = [
                ts for ts in self.ip_requests[ip]
                if ts > cutoff_time
            ]
            if not self.ip_requests[ip]:
                del self.ip_requests[ip]

    def _get_total_requests(self, ip: str) -> int:
        """获取指定时间窗口内的总请求数"""
        return sum(count for _, count in self.requests.get(ip, []))

    def _get_ip_requests(self, ip: str) -> int:
        """获取指定时间窗口内的IP请求数"""
        return len(self.ip_requests.get(ip, []))

    async def __call__(self, request: Request, call_next: Callable):
        """执行速率限制检查"""
        client_ip = request.client.host
        current_time = time.time()

        # 清理过期记录
        self._cleanup_old_requests(current_time)

        # 检查 IP 白名单/黑名单
        if not ip_filter.is_allowed(client_ip):
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="访问被拒绝"
            )

        # 验证请求大小
        validate_request_size(request, config.max_file_size_mb)

        # 检查单IP请求数限制
        ip_request_count = self._get_ip_requests(client_ip)
        if ip_request_count >= self.per_ip:
            logger.warning(
                f"[RATE_LIMIT] IP {client_ip} exceeded per-IP rate limit: "
                f"{ip_request_count}/{self.per_ip}"
            )
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"请求过于频繁，每IP每{self.time_window}秒最多{self.per_ip}次请求"
            )

        # 记录请求
        start_time = time.time()

        # 添加请求记录
        if client_ip not in self.requests:
            self.requests[client_ip] = []
        if client_ip not in self.ip_requests:
            self.ip_requests[client_ip] = []

        self.requests[client_ip].append((current_time, 1))
        self.ip_requests[client_ip].append(current_time)

        # 执行请求
        response = await call_next(request)

        # 记录响应时间
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-RateLimit-Limit"] = str(self.per_ip)
        response.headers["X-RateLimit-Remaining"] = str(self.per_ip - ip_request_count - 1)

        # 记录日志
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.3f}s - "
            f"IP: {client_ip}"
        )

        return response


class RequestLoggingMiddleware:
    """请求日志中间件"""

    async def __call__(self, request: Request, call_next: Callable):
        """记录请求和响应"""
        # 记录请求
        logger.info(f"Request: {request.method} {request.url.path}")

        # 执行请求
        response = await call_next(request)

        # 记录响应
        logger.info(f"Response: {response.status_code}")

        return response


# ========== CORS 中间件配置 ==========

def get_cors_middleware(allow_origins: list = None) -> Middleware:
    """
    获取 CORS 中间件

    Args:
        allow_origins: 允许的源列表

    Returns:
        Middleware: CORS 中间件
    """
    if allow_origins is None:
        allow_origins = config.allowed_origins

    return Middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
        max_age=600
    )


# ========== 受信任主机中间件配置 ==========

def get_trusted_host_middleware(allowed_hosts: list = None) -> Middleware:
    """
    获取受信任主机中间件

    Args:
        allowed_hosts: 允许的主机列表

    Returns:
        Middleware: 受信任主机中间件
    """
    if allowed_hosts is None:
        allowed_hosts = ["*"]  # 开发环境允许所有主机

    return Middleware(
        TrustedHostMiddleware,
        allowed_hosts=allowed_hosts
    )


# ========== 所有中间件 ==========

def get_all_middlewares(production: bool = False) -> list:
    """
    获取所有中间件

    Args:
        production: 是否为生产环境

    Returns:
        list: 中间件列表
    """
    middlewares = [
        get_cors_middleware(),
        get_trusted_host_middleware([] if production else ["*"]),
        SecurityHeadersMiddleware,
        RateLimitMiddleware,
        RequestLoggingMiddleware
    ]

    return middlewares
