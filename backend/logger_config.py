"""
后端日志配置
统一管理日志输出到控制台和文件
"""
import logging
import sys
import builtins
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime
import asyncio
from queue import Queue
import threading

class UnbufferedStreamHandler(logging.StreamHandler):
    """无缓冲的流处理器，避免 Windows 控制台阻塞"""

    def emit(self, record):
        try:
            msg = self.format(record)
            stream = self.stream
            # 强制刷新输出
            stream.write(msg + self.terminator)
            stream.flush()
        except Exception:
            self.handleError(record)


class AsyncLogHandler:
    """异步日志处理器 - 使用独立线程处理日志输出"""

    def __init__(self, max_queue_size: int = 1000):
        self.queue = Queue(maxsize=max_queue_size)
        self._running = False
        self._thread = None

    def start(self):
        """启动日志处理线程"""
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._process_logs, daemon=True)
        self._thread.start()

    def stop(self):
        """停止日志处理线程"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)

    def _process_logs(self):
        """处理日志队列中的日志"""
        while self._running or not self.queue.empty():
            try:
                log_entry = self.queue.get(timeout=0.1)
                print(log_entry, flush=True)
            except:
                continue

    def log(self, message: str):
        """添加日志到队列"""
        try:
            self.queue.put_nowait(message)
        except:
            # 队列满时直接输出
            print(message, flush=True)


# 全局异步日志处理器
_async_log_handler = None


def get_async_log_handler() -> AsyncLogHandler:
    """获取全局异步日志处理器"""
    global _async_log_handler
    if _async_log_handler is None:
        _async_log_handler = AsyncLogHandler()
        _async_log_handler.start()
    return _async_log_handler


def _safe_print(*args, **kwargs):
    """安全的 print 函数，强制刷新输出流避免 Windows 阻塞"""
    # 确保 flush 默认为 True
    kwargs.setdefault('flush', True)
    # 调用原始 print
    _original_print(*args, **kwargs)


# 保存原始 print 函数
_original_print = builtins.print

def redirect_print_to_unbuffered():
    """将全局 print 重定向到无缓冲版本"""
    builtins.print = _safe_print


def setup_logger(name: str = "app", log_dir: str = None, redirect_print: bool = True) -> logging.Logger:
    """
    配置并返回一个 logger 实例

    Args:
        name: logger 名称
        log_dir: 日志目录，默认为 backend/logs
        redirect_print: 是否重定向全局 print 到无缓冲版本

    Returns:
        配置好的 logger 实例
    """
    # 如果需要，重定向全局 print
    if redirect_print:
        redirect_print_to_unbuffered()

    # 启动异步日志处理器
    get_async_log_handler()

    if log_dir is None:
        # 默认日志目录
        current_dir = Path(__file__).parent
        log_dir = current_dir / "logs"

    # 创建日志目录
    log_dir.mkdir(parents=True, exist_ok=True)

    # 创建 logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    # 日志格式
    detailed_format = logging.Formatter(
        '[%(asctime)s] [%(levelname)8s] [%(name)s:%(lineno)d] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    simple_format = logging.Formatter(
        '[%(asctime)s] [%(levelname)8s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台处理器 - 使用无缓冲处理器避免 Windows 阻塞
    console_handler = UnbufferedStreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)  # 改为DEBUG级别以显示记忆调试信息
    console_handler.setFormatter(simple_format)
    logger.addHandler(console_handler)

    # 普通日志文件处理器（INFO及以上）
    log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(detailed_format)
    logger.addHandler(file_handler)

    # 错误日志文件处理器（ERROR及以上）
    error_file = log_dir / f"error_{datetime.now().strftime('%Y%m%d')}.log"
    error_handler = RotatingFileHandler(
        error_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_format)
    logger.addHandler(error_handler)

    return logger


# 创建全局 logger
logger = setup_logger("app")
