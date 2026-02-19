"""
安全中间件
提供 CSRF 保护、CSP 安全头等安全功能
"""

import secrets
import json
import logging
from typing import Optional, Dict, Any
from fastapi import Request, Response
from fastapi.middleware import Middleware
from fastapi.middleware.base import BaseHTTPMiddleware
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


class CSRFMiddleware(BaseHTTPMiddleware):
    """CSRF 保护中间件"""

    def __init__(self, app, csrf_secret: str = None):
        super().__init__(app)
        self.csrf_secret = csrf_secret or secrets.token_hex(32)
        self.token_length = 32

    def generate_token(self) -> str:
        """生成 CSRF Token"""
        return secrets.token_urlsafe(self.token_length)

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        # 对于安全方法（GET, HEAD, OPTIONS），跳过CSRF检查
        if request.method in ["GET", "HEAD", "OPTIONS"]:
            response = await call_next(request)
            # 在响应中设置CSRF Token
            response.headers["X-CSRF-Token"] = self.generate_token()
            return response

        # 对于非安全方法，检查CSRF Token
        csrf_token = request.headers.get("X-CSRF-Token")

        if not csrf_token:
            return JSONResponse(
                status_code=403,
                content={"detail": "CSRF Token 缺失"}
            )

        # TODO: 验证CSRF Token（需要与session关联）
        # 这里简化处理，实际应该验证token是否与session中的匹配

        response = await call_next(request)
        return response


class CSPMiddleware(BaseHTTPMiddleware):
    """内容安全策略中间件"""

    def __init__(
        self,
        app,
        enabled: bool = True,
        policy: Dict[str, str] = None,
        report_only: bool = False
    ):
        super().__init__(app)
        self.enabled = enabled
        self.report_only = report_only
        self.policy = policy or self._get_default_policy()

    def _get_default_policy(self) -> Dict[str, str]:
        """获取默认CSP策略"""
        return {
            "default-src": "'self'",
            "script-src": "'self' 'unsafe-inline' 'unsafe-eval'",
            "style-src": "'self' 'unsafe-inline'",
            "img-src": "'self' data: https:",
            "font-src": "'self' data:",
            "connect-src": "'self' ws: wss:",
            "frame-ancestors": "'none'",
            "base-uri": "'self'",
            "form-action": "'self'",
            "frame-src": "'none'",
            "object-src": "'none'",
            "media-src": "'self'",
            "manifest-src": "'self'",
            "worker-src": "'self'",
            "prefetch-src": "'self'",
            "navigate-to": "'self'",
            "upgrade-insecure-requests": ""
        }

    def build_csp_header(self) -> str:
        """构建CSP头"""
        if not self.enabled:
            return ""

        policy_str = []
        for directive, sources in self.policy.items():
            policy_str.append(f"{directive} {sources}")

        csp_value = "; ".join(policy_str)

        return csp_value

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        response = await call_next(request)

        # 添加CSP头
        csp_header = self.build_csp_header()
        if csp_header:
            header_name = (
                "Content-Security-Policy-Report-Only"
                if self.report_only
                else "Content-Security-Policy"
            )
            response.headers[header_name] = csp_header

        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """安全响应头中间件"""

    def __init__(
        self,
        app,
        enabled: bool = True,
        custom_headers: Dict[str, str] = None
    ):
        super().__init__(app)
        self.enabled = enabled
        self.custom_headers = custom_headers or {}

    def get_security_headers(self) -> Dict[str, str]:
        """获取安全头"""
        headers = {
            # 防止MIME类型嗅探
            "X-Content-Type-Options": "nosniff",

            # 防止点击劫持
            "X-Frame-Options": "DENY",

            # XSS保护
            "X-XSS-Protection": "1; mode=block",

            # HSTS（仅HTTPS）
            # "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",

            # 推荐人策略
            "Referrer-Policy": "strict-origin-when-cross-origin",

            # 权限策略（替代Feature-Policy）
            "Permissions-Policy": (
                "geolocation=(), "
                "microphone=(), "
                "camera=(), "
                "payment=(), "
                "usb=(), "
                "magnetometer=(), "
                "gyroscope=(), "
                "accelerometer=()"
            ),

            # 跨域资源策略
            "Cross-Origin-Resource-Policy": "same-origin",

            # 跨域嵌入策略
            "Cross-Origin-Embedder-Policy": "require-corp",

            # 跨域打开者策略
            "Cross-Origin-Opener-Policy": "same-origin",
        }

        # 合并自定义头
        headers.update(self.custom_headers)

        return headers

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        response = await call_next(request)

        # 添加安全头
        if self.enabled:
            headers = self.get_security_headers()
            for header_name, header_value in headers.items():
                response.headers[header_name] = header_value

        return response


class XSSProtectionMiddleware(BaseHTTPMiddleware):
    """XSS 防护中间件"""

    def __init__(
        self,
        app,
        enabled: bool = True,
        sanitize_query: bool = True,
        sanitize_body: bool = True
    ):
        super().__init__(app)
        self.enabled = enabled
        self.sanitize_query = sanitize_query
        self.sanitize_body = sanitize_body

    def _sanitize_input(self, input_str: str) -> str:
        """清理输入"""
        if not input_str:
            return input_str

        # HTML转义
        html_escape_table = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#x27;',
            '/': '&#x2F;'
        }

        return ''.join(html_escape_table.get(c, c) for c in input_str)

    def _sanitize_dict(self, data: dict) -> dict:
        """清理字典"""
        sanitized = {}
        for key, value in data.items():
            if isinstance(value, str):
                sanitized[key] = self._sanitize_input(value)
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_dict(value)
            elif isinstance(value, list):
                sanitized[key] = [self._sanitize_input(v) if isinstance(v, str) else v for v in value]
            else:
                sanitized[key] = value
        return sanitized

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        if self.enabled:
            # 清理查询参数
            if self.sanitize_query:
                sanitized_query = {}
                for key, value in request.query_params.items():
                    sanitized_query[key] = self._sanitize_input(value)
                # 修改查询参数（需要复制request，这里简化处理）

            # 清理请求体
            if self.sanitize_body and request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.body()
                    if body:
                        try:
                            json_data = json.loads(body.decode())
                            sanitized_data = self._sanitize_dict(json_data)
                            # 修改请求体（需要复制request，这里简化处理）
                        except json.JSONDecodeError:
                            pass
                except Exception as e:
                    logger.error(f"[XSS防护] 清理请求体失败: {e}")

        response = await call_next(request)
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """速率限制中间件"""

    def __init__(
        self,
        app,
        enabled: bool = True,
        max_requests: int = 100,
        period: int = 60
    ):
        super().__init__(app)
        self.enabled = enabled
        self.max_requests = max_requests
        self.period = period
        self.request_history: Dict[str, list] = {}

    def _get_client_id(self, request: Request) -> str:
        """获取客户端ID"""
        # 优先使用用户ID
        if hasattr(request.state, 'user_id') and request.state.user_id:
            return f"user:{request.state.user_id}"

        # 其次使用IP
        return request.client.host if request.client else "unknown"

    def _check_rate_limit(self, client_id: str) -> bool:
        """检查速率限制"""
        import time
        now = time.time()

        if client_id not in self.request_history:
            self.request_history[client_id] = []

        # 清理过期记录
        self.request_history[client_id] = [
            timestamp
            for timestamp in self.request_history[client_id]
            if now - timestamp < self.period
        ]

        # 检查请求数
        if len(self.request_history[client_id]) >= self.max_requests:
            return False

        # 记录请求
        self.request_history[client_id].append(now)
        return True

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        if self.enabled:
            client_id = self._get_client_id(request)

            if not self._check_rate_limit(client_id):
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": f"请求过于频繁，请 {self.period} 秒后再试",
                        "retry_after": self.period
                    }
                )

        response = await call_next(request)
        return response


class IPWhitelistMiddleware(BaseHTTPMiddleware):
    """IP 白名单中间件"""

    def __init__(
        self,
        app,
        enabled: bool = False,
        whitelist: list = None,
        blacklist: list = None
    ):
        super().__init__(app)
        self.enabled = enabled
        self.whitelist = whitelist or []
        self.blacklist = blacklist or []

    def _is_allowed_ip(self, ip: str) -> bool:
        """检查IP是否允许"""
        # 优先检查黑名单
        if ip in self.blacklist:
            return False

        # 如果有白名单，检查白名单
        if self.whitelist:
            return ip in self.whitelist

        return True

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """处理请求"""
        if self.enabled and request.client:
            ip = request.client.host

            if not self._is_allowed_ip(ip):
                logger.warning(f"[IP白名单] IP被拒绝: {ip}")
                return JSONResponse(
                    status_code=403,
                    content={"detail": "IP地址被拒绝访问"}
                )

        response = await call_next(request)
        return response


def get_security_middleware_stack(
    csrf_enabled: bool = True,
    csp_enabled: bool = True,
    security_headers_enabled: bool = True,
    xss_protection_enabled: bool = True,
    rate_limit_enabled: bool = True,
    ip_whitelist_enabled: bool = False,
    whitelist: list = None,
    blacklist: list = None
) -> list:
    """获取安全中间件栈"""
    middleware = []

    if csrf_enabled:
        middleware.append(CSRFMiddleware)

    if csp_enabled:
        middleware.append(CSPMiddleware)

    if security_headers_enabled:
        middleware.append(SecurityHeadersMiddleware)

    if xss_protection_enabled:
        middleware.append(XSSProtectionMiddleware)

    if rate_limit_enabled:
        middleware.append(RateLimitMiddleware)

    if ip_whitelist_enabled:
        middleware.append(IPWhitelistMiddleware)

    return middleware


# 装饰器函数
def add_security_headers(app, custom_headers: dict = None):
    """为FastAPI应用添加安全头"""
    @app.middleware("http")
    async def add_security_headers_middleware(request: Request, call_next):
        response = await call_next(request)

        # 默认安全头
        headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }

        # 自定义头
        if custom_headers:
            headers.update(custom_headers)

        for header_name, header_value in headers.items():
            response.headers[header_name] = header_value

        return response

    return app
