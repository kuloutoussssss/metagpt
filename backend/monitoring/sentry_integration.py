"""
Sentry 错误追踪集成
提供应用程序错误追踪和监控
"""

import logging
import os
import traceback
from typing import Optional, Dict, Any, Callable
from functools import wraps
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class SentryIntegration:
    """Sentry 集成类"""

    def __init__(self, dsn: Optional[str] = None, enabled: bool = True):
        """
        初始化 Sentry 集成

        Args:
            dsn: Sentry DSN
            enabled: 是否启用
        """
        self.dsn = dsn or os.getenv("SENTRY_DSN")
        self.enabled = enabled and bool(self.dsn)
        self.client = None
        self._init_sentry()

    def _init_sentry(self):
        """初始化 Sentry"""
        if not self.enabled:
            logger.info("[Sentry] Sentry 集成未启用")
            return

        try:
            import sentry_sdk
            from sentry_sdk.integrations.fastapi import FastApiIntegration
            from sentry_sdk.integrations.asyncio import AsyncioIntegration
            from sentry_sdk.integrations.logging import LoggingIntegration
            from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

            # 配置 Sentry
            sentry_sdk.init(
                dsn=self.dsn,
                integrations=[
                    FastApiIntegration(),
                    AsyncioIntegration(),
                    LoggingIntegration(),
                    SqlalchemyIntegration(),
                ],
                traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
                profiles_sample_rate=float(os.getenv("SENTRY_PROFILES_SAMPLE_RATE", "0.0")),
                environment=os.getenv("ENVIRONMENT", "development"),
                release=os.getenv("APP_VERSION", "1.0.0"),
                before_send=self._before_send,
                before_breadcrumb=self._before_breadcrumb,
                ignore_errors=[
                    KeyboardInterrupt,
                    SystemExit,
                ],
                max_breadcrumbs=100,
            )

            self.client = sentry_sdk
            logger.info("[Sentry] Sentry 集成已启用")

        except ImportError:
            logger.warning("[Sentry] sentry-sdk 未安装，Sentry 集成不可用")
            self.enabled = False
        except Exception as e:
            logger.error(f"[Sentry] 初始化 Sentry 失败: {e}")
            self.enabled = False

    def _before_send(self, event: Dict[str, Any], hint: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """在发送事件前的回调"""

        # 过滤敏感信息
        if 'request' in event:
            self._sanitize_request(event['request'])

        # 添加自定义上下文
        event['contexts']['app'] = {
            'app_name': os.getenv("APP_NAME", "MetaGPT"),
            'version': os.getenv("APP_VERSION", "1.0.0"),
        }

        return event

    def _before_breadcrumb(self, breadcrumb: Dict[str, Any], hint: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """在添加面包屑前的回调"""

        # 过滤敏感信息的面包屑
        if breadcrumb.get('category') == 'http':
            if 'data' in breadcrumb:
                self._sanitize_request(breadcrumb['data'])

        return breadcrumb

    def _sanitize_request(self, request_data: Dict[str, Any]):
        """清理请求数据中的敏感信息"""

        sensitive_keys = [
            'password', 'token', 'api_key', 'secret',
            'access_token', 'refresh_token', 'authorization',
            'x-api-key', 'x-auth-token'
        ]

        for key in list(request_data.keys()):
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                request_data[key] = '********'

        # 清理headers
        if 'headers' in request_data:
            for key in list(request_data['headers'].keys()):
                if any(sensitive in key.lower() for sensitive in sensitive_keys):
                    request_data['headers'][key] = '********'

        # 清理cookies
        if 'cookies' in request_data:
            for key in list(request_data['cookies'].keys()):
                if any(sensitive in key.lower() for sensitive in sensitive_keys):
                    request_data['cookies'][key] = '********'

    def capture_exception(self, exc: Exception, **kwargs):
        """捕获异常"""
        if not self.enabled:
            return

        try:
            self.client.capture_exception(exc, **kwargs)
        except Exception as e:
            logger.error(f"[Sentry] 捕获异常失败: {e}")

    def capture_message(self, message: str, level: str = "info", **kwargs):
        """捕获消息"""
        if not self.enabled:
            return

        try:
            self.client.capture_message(message, level=level, **kwargs)
        except Exception as e:
            logger.error(f"[Sentry] 捕获消息失败: {e}")

    def set_user(self, user_id: str, username: str = None, email: str = None):
        """设置用户信息"""
        if not self.enabled:
            return

        try:
            self.client.set_user({
                'id': user_id,
                'username': username,
                'email': email,
            })
        except Exception as e:
            logger.error(f"[Sentry] 设置用户信息失败: {e}")

    def set_tag(self, key: str, value: str):
        """设置标签"""
        if not self.enabled:
            return

        try:
            self.client.set_tag(key, value)
        except Exception as e:
            logger.error(f"[Sentry] 设置标签失败: {e}")

    def set_context(self, key: str, value: Dict[str, Any]):
        """设置上下文"""
        if not self.enabled:
            return

        try:
            self.client.set_context(key, value)
        except Exception as e:
            logger.error(f"[Sentry] 设置上下文失败: {e}")

    def add_breadcrumb(
        self,
        message: str,
        category: str = "default",
        level: str = "info",
        **kwargs
    ):
        """添加面包屑"""
        if not self.enabled:
            return

        try:
            self.client.add_breadcrumb(
                message=message,
                category=category,
                level=level,
                **kwargs
            )
        except Exception as e:
            logger.error(f"[Sentry] 添加面包屑失败: {e}")

    def push_scope(self) -> contextmanager:
        """推送作用域"""
        if not self.enabled:
            @contextmanager
            def dummy_scope():
                yield
            return dummy_scope()

        try:
            return self.client.push_scope()
        except Exception as e:
            logger.error(f"[Sentry] 推送作用域失败: {e}")

            @contextmanager
            def dummy_scope():
                yield
            return dummy_scope()


# 全局 Sentry 实例
_global_sentry: Optional[SentryIntegration] = None


def get_sentry() -> Optional[SentryIntegration]:
    """获取全局 Sentry 实例"""
    global _global_sentry
    if _global_sentry is None:
        _global_sentry = SentryIntegration()
    return _global_sentry


def init_sentry(dsn: str = None, enabled: bool = True) -> Optional[SentryIntegration]:
    """初始化 Sentry"""
    global _global_sentry
    _global_sentry = SentryIntegration(dsn, enabled)
    return _global_sentry


# 装饰器
def sentry_trace(func: Callable) -> Callable:
    """Sentry 追踪装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        sentry = get_sentry()

        if not sentry or not sentry.enabled:
            return await func(*args, **kwargs)

        # 添加面包屑
        sentry.add_breadcrumb(
            message=f"调用函数: {func.__name__}",
            category="function",
            level="info"
        )

        try:
            result = await func(*args, **kwargs)
            return result
        except Exception as e:
            # 捕获异常
            sentry.capture_exception(e)
            # 记录错误面包屑
            sentry.add_breadcrumb(
                message=f"函数错误: {func.__name__} - {str(e)}",
                category="error",
                level="error"
            )
            raise

    return wrapper


def sentry_transaction(name: str, op: str = "function"):
    """Sentry 事务装饰器"""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            sentry = get_sentry()

            if not sentry or not sentry.enabled:
                return await func(*args, **kwargs)

            # 开始事务
            with sentry.client.start_transaction(name=name, op=op) as transaction:
                # 设置标签
                transaction.set_tag("function", func.__name__)

                try:
                    result = await func(*args, **kwargs)
                    transaction.set_status("ok")
                    return result
                except Exception as e:
                    transaction.set_status("internal_error")
                    sentry.capture_exception(e)
                    raise

        return wrapper

    return decorator


# 上下文管理器
@contextmanager
def sentry_context(
    user_id: str = None,
    username: str = None,
    tags: Dict[str, str] = None,
    context: Dict[str, Any] = None
):
    """Sentry 上下文管理器"""

    sentry = get_sentry()

    if not sentry or not sentry.enabled:
        yield
        return

    try:
        # 设置用户信息
        if user_id:
            sentry.set_user(user_id, username)

        # 设置标签
        if tags:
            for key, value in tags.items():
                sentry.set_tag(key, value)

        # 设置上下文
        if context:
            for key, value in context.items():
                sentry.set_context(key, value)

        yield

    finally:
        # 清除作用域
        pass


class SentryLogger:
    """集成 Sentry 的日志记录器"""

    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.sentry = get_sentry()

    def debug(self, msg: str, *args, **kwargs):
        self.logger.debug(msg, *args, **kwargs)

    def info(self, msg: str, *args, **kwargs):
        self.logger.info(msg, *args, **kwargs)

    def warning(self, msg: str, *args, **kwargs):
        self.logger.warning(msg, *args, **kwargs)

    def error(
        self,
        msg: str,
        exc_info: bool = True,
        capture_sentry: bool = True,
        **kwargs
    ):
        """记录错误"""
        self.logger.error(msg, exc_info=exc_info, **kwargs)

        if capture_sentry and self.sentry and self.sentry.enabled:
            if exc_info:
                self.sentry.capture_exception(kwargs.get('exc'))
            else:
                self.sentry.capture_message(msg, level="error")

    def critical(
        self,
        msg: str,
        exc_info: bool = True,
        capture_sentry: bool = True,
        **kwargs
    ):
        """记录严重错误"""
        self.logger.critical(msg, exc_info=exc_info, **kwargs)

        if capture_sentry and self.sentry and self.sentry.enabled:
            if exc_info:
                self.sentry.capture_exception(kwargs.get('exc'))
            else:
                self.sentry.capture_message(msg, level="critical")

    def exception(self, msg: str, *args, **kwargs):
        """记录异常"""
        self.logger.exception(msg, *args, **kwargs)

        if self.sentry and self.sentry.enabled:
            self.sentry.capture_exception(kwargs.get('exc'))
