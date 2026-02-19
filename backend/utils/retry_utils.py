"""
统一的重试机制工具
支持指数退避策略
"""

import asyncio
import traceback
from typing import Callable, Type, Tuple, Optional, List
from functools import wraps

# 全局回调函数，用于发送WebSocket消息
retry_callback = None

def set_retry_callback(callback: Optional[Callable]):
    """设置全局重试回调函数"""
    global retry_callback
    retry_callback = callback


def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retryable_exceptions: Optional[Tuple[Type[Exception], ...]] = None,
    retryable_error_messages: Optional[List[str]] = None,
    on_retry_callback: Optional[Callable] = None
):
    """
    带指数退避的重试装饰器

    Args:
        max_retries: 最大重试次数
        base_delay: 基础延迟（秒）
        max_delay: 最大延迟（秒）
        exponential_base: 指数退避基数
        jitter: 是否添加随机抖动（避免雷击效应）
        retryable_exceptions: 可重试的异常类型元组
        retryable_error_messages: 可重试的错误消息关键词列表
        on_retry_callback: 重试回调函数 (attempt, exception, delay) -> None

    Returns:
        装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)

                except asyncio.CancelledError:
                    # 取消操作不应重试,直接向上抛出
                    raise
                except Exception as e:
                    last_exception = e
                    error_msg = str(e).lower()

                    # 检查是否可重试
                    should_retry = False

                    # 检查异常类型
                    if retryable_exceptions and isinstance(e, retryable_exceptions):
                        should_retry = True
                    # 检查错误消息
                    elif retryable_error_messages and any(
                        keyword.lower() in error_msg for keyword in retryable_error_messages
                    ):
                        should_retry = True
                    # 默认可重试的错误
                    elif any(keyword in error_msg for keyword in [
                        "timeout", "超时",
                        "connection", "连接",
                        "429", "rate limit", "限流",
                        "500", "502", "503", "504",
                        "负载", "overload",
                        "temporary", "临时",
                        "network", "网络"
                    ]):
                        should_retry = True

                    # 如果不可重试，直接抛出异常
                    if not should_retry or attempt == max_retries - 1:
                        print(f"[重试失败] {func.__name__} 在尝试 {attempt + 1}/{max_retries} 后失败: {e}")
                        traceback.print_exc()
                        # 调用全局回调通知重试失败（同步版本）
                        if retry_callback:
                            try:
                                retry_callback({
                                    "type": "retry_failed",
                                    "message": f"❌ {func.__name__} 重试失败: {str(e)}"
                                })
                            except Exception as cb_err:
                                print(f"[警告] 重试回调执行失败: {cb_err}")
                        raise

                    # 计算延迟时间（指数退避 + 抖动）
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)
                    if jitter:
                        import random
                        delay *= (0.8 + 0.4 * random.random())  # 0.8x ~ 1.2x

                    print(f"[重试中] {func.__name__} 尝试 {attempt + 1}/{max_retries} 失败: {e}，等待 {delay:.1f} 秒后重试...")

                    # 调用全局回调通知重试
                    if retry_callback:
                        await retry_callback({
                            "type": "retry_attempt",
                            "message": f"🔄 {func.__name__} 第 {attempt + 1}/{max_retries} 次重试: {str(e)}，等待 {delay:.1f} 秒"
                        })

                    # 调用重试回调
                    if on_retry_callback:
                        await on_retry_callback(attempt + 1, e, delay)

                    # 等待后重试
                    await asyncio.sleep(delay)

            # 所有重试都失败
            raise last_exception if last_exception else Exception(f"{func.__name__} 重试失败")

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)

                except asyncio.CancelledError:
                    # 取消操作不应重试,直接向上抛出
                    raise
                except Exception as e:
                    last_exception = e
                    error_msg = str(e).lower()

                    # 检查是否可重试
                    should_retry = False

                    # 检查异常类型
                    if retryable_exceptions and isinstance(e, retryable_exceptions):
                        should_retry = True
                    # 检查错误消息
                    elif retryable_error_messages and any(
                        keyword.lower() in error_msg for keyword in retryable_error_messages
                    ):
                        should_retry = True
                    # 默认可重试的错误
                    elif any(keyword in error_msg for keyword in [
                        "timeout", "超时",
                        "connection", "连接",
                        "429", "rate limit", "限流",
                        "500", "502", "503", "504",
                        "负载", "overload",
                        "temporary", "临时",
                        "network", "网络"
                    ]):
                        should_retry = True

                    # 如果不可重试，直接抛出异常
                    if not should_retry or attempt == max_retries - 1:
                        print(f"[重试失败] {func.__name__} 在尝试 {attempt + 1}/{max_retries} 后失败: {e}")
                        traceback.print_exc()
                        # 调用全局回调通知重试失败（同步版本）
                        if retry_callback:
                            try:
                                retry_callback({
                                    "type": "retry_failed",
                                    "message": f"❌ {func.__name__} 重试失败: {str(e)}"
                                })
                            except Exception as cb_err:
                                print(f"[警告] 重试回调执行失败: {cb_err}")
                        raise

                    # 计算延迟时间（指数退避 + 抖动）
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)
                    if jitter:
                        import random
                        delay *= (0.8 + 0.4 * random.random())  # 0.8x ~ 1.2x

                    print(f"[重试中] {func.__name__} 尝试 {attempt + 1}/{max_retries} 失败: {e}，等待 {delay:.1f} 秒后重试...")

                    # 调用全局回调通知重试（同步版本）
                    if retry_callback:
                        try:
                            retry_callback({
                                "type": "retry_attempt",
                                "message": f"🔄 {func.__name__} 第 {attempt + 1}/{max_retries} 次重试: {str(e)}，等待 {delay:.1f} 秒"
                            })
                        except Exception as cb_err:
                            print(f"[警告] 重试回调执行失败: {cb_err}")

                    # 调用重试回调
                    if on_retry_callback:
                        on_retry_callback(attempt + 1, e, delay)

                    # 等待后重试
                    import time
                    time.sleep(delay)

            # 所有重试都失败
            raise last_exception if last_exception else Exception(f"{func.__name__} 重试失败")

        # 判断是同步还是异步函数
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


# LLM 调用专用重试装饰器
def retry_llm_call(
    max_retries: int = 3,
    on_retry_callback: Optional[Callable] = None
):
    """
    LLM 调用专用重试装饰器

    针对常见的 LLM API 错误进行重试：
    - 超时错误
    - 限流错误 (429)
    - 服务器错误 (5xx)
    - 网络连接错误
    - 负载饱和

    Args:
        max_retries: 最大重试次数
        on_retry_callback: 重试回调函数

    Returns:
        装饰器函数
    """
    return retry_with_backoff(
        max_retries=max_retries,
        base_delay=2.0,
        max_delay=60.0,
        exponential_base=2.0,
        jitter=True,
        retryable_error_messages=[
            "timeout", "超时",
            "connection", "连接",
            "429", "rate limit", "限流", "令牌验证失败", "invalid api key", "authentication",
            "500", "502", "503", "504",
            "负载", "overload", "saturation",
            "temporary", "临时",
            "network", "网络",
            "econnrefused", "host unreachable"
        ],
        on_retry_callback=on_retry_callback
    )
