
"""
打印辅助工具 - 统一管理控制台输出，避免 Windows 控制台阻塞
"""
import sys
from pathlib import Path as PathlibPath
import asyncio
from typing import Optional

# 添加父目录到路径以导入 logger
sys.path.insert(0, str(PathlibPath(__file__).parent.parent))
from logger_config import logger


class PrintHelper:
    """打印辅助类 - 使用 logger 替代 print，避免阻塞"""

    _instance = None
    _lock = asyncio.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @staticmethod
    def debug(message: str, flush: bool = True):
        """调试信息"""
        logger.debug(message)

    @staticmethod
    def info(message: str, flush: bool = True):
        """一般信息"""
        logger.info(message)

    @staticmethod
    def warning(message: str, flush: bool = True):
        """警告信息"""
        logger.warning(message)

    @staticmethod
    def error(message: str, flush: bool = True):
        """错误信息"""
        logger.error(message)

    @staticmethod
    def print(message: str, level: str = "info", flush: bool = True):
        """通用打印方法"""
        if level == "debug":
            PrintHelper.debug(message)
        elif level == "warning":
            PrintHelper.warning(message)
        elif level == "error":
            PrintHelper.error(message)
        else:
            PrintHelper.info(message)


# 创建全局实例
print_helper = PrintHelper()


# 便捷函数
def print_debug(message: str):
    """打印调试信息"""
    print_helper.debug(message)


def print_info(message: str):
    """打印一般信息"""
    print_helper.info(message)


def print_warning(message: str):
    """打印警告信息"""
    print_helper.warning(message)


def print_error(message: str):
    """打印错误信息"""
    print_helper.error(message)
