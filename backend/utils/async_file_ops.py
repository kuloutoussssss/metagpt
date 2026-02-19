"""
异步文件操作工具
使用 aiofiles 提供异步文件读写功能
"""
import asyncio
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

try:
    import aiofiles
    HAS_AIOFILES = True
except ImportError:
    HAS_AIOFILES = False
    logger.warning("aiofiles 未安装，将使用同步文件操作")


async def read_file_async(file_path: str, encoding: str = 'utf-8') -> Optional[str]:
    """
    异步读取文件

    Args:
        file_path: 文件路径
        encoding: 文件编码

    Returns:
        文件内容，如果读取失败返回 None
    """
    try:
        if HAS_AIOFILES:
            async with aiofiles.open(file_path, 'r', encoding=encoding) as f:
                return await f.read()
        else:
            # 回退到同步操作
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                lambda: Path(file_path).read_text(encoding=encoding)
            )
    except Exception as e:
        logger.error(f"读取文件失败 {file_path}: {e}")
        return None


async def write_file_async(file_path: str, content: str, encoding: str = 'utf-8') -> bool:
    """
    异步写入文件

    Args:
        file_path: 文件路径
        content: 要写入的内容
        encoding: 文件编码

    Returns:
        是否成功
    """
    try:
        # 确保目录存在
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        if HAS_AIOFILES:
            async with aiofiles.open(file_path, 'w', encoding=encoding) as f:
                await f.write(content)
        else:
            # 回退到同步操作
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: Path(file_path).write_text(content, encoding=encoding)
            )
        return True
    except Exception as e:
        logger.error(f"写入文件失败 {file_path}: {e}")
        return False


async def append_file_async(file_path: str, content: str, encoding: str = 'utf-8') -> bool:
    """
    异步追加内容到文件

    Args:
        file_path: 文件路径
        content: 要追加的内容
        encoding: 文件编码

    Returns:
        是否成功
    """
    try:
        # 确保目录存在
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        if HAS_AIOFILES:
            async with aiofiles.open(file_path, 'a', encoding=encoding) as f:
                await f.write(content)
        else:
            # 回退到同步操作
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: Path(file_path).write_text(content, encoding=encoding, mode='a')
            )
        return True
    except Exception as e:
        logger.error(f"追加文件失败 {file_path}: {e}")
        return False


async def read_file_lines_async(file_path: str, encoding: str = 'utf-8') -> Optional[list]:
    """
    异步读取文件行

    Args:
        file_path: 文件路径
        encoding: 文件编码

    Returns:
        文件行列表，如果读取失败返回 None
    """
    try:
        if HAS_AIOFILES:
            async with aiofiles.open(file_path, 'r', encoding=encoding) as f:
                lines = []
                async for line in f:
                    lines.append(line.rstrip('\n'))
                return lines
        else:
            # 回退到同步操作
            loop = asyncio.get_event_loop()
            content = await loop.run_in_executor(
                None,
                lambda: Path(file_path).read_text(encoding=encoding)
            )
            return content.splitlines()
    except Exception as e:
        logger.error(f"读取文件行失败 {file_path}: {e}")
        return None


async def file_exists_async(file_path: str) -> bool:
    """
    异步检查文件是否存在

    Args:
        file_path: 文件路径

    Returns:
        文件是否存在
    """
    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: Path(file_path).exists()
        )
    except Exception as e:
        logger.error(f"检查文件存在失败 {file_path}: {e}")
        return False


async def get_file_size_async(file_path: str) -> Optional[int]:
    """
    异步获取文件大小

    Args:
        file_path: 文件路径

    Returns:
        文件大小（字节），如果失败返回 None
    """
    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: Path(file_path).stat().st_size
        )
    except Exception as e:
        logger.error(f"获取文件大小失败 {file_path}: {e}")
        return None
