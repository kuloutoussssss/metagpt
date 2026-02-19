"""
数据库连接管理
提供异步数据库连接的上下文管理器
"""
import aiosqlite
import logging
from pathlib import Path
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """数据库连接管理类（异步版本）"""

    def __init__(self, db_path: str = None):
        """
        初始化数据库连接管理器

        Args:
            db_path: 数据库文件路径，默认为 backend/data/tasks.db
        """
        if db_path is None:
            db_path = Path(__file__).parent.parent / "data" / "tasks.db"

        self.db_path = str(db_path)
        self.db_path = Path(self.db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @asynccontextmanager
    async def get_connection(self):
        """获取数据库连接（异步上下文管理器）"""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row  # 允许通过列名访问
            await conn.execute("PRAGMA foreign_keys = ON")  # 启用外键约束
            await conn.execute("PRAGMA journal_mode = WAL")  # 启用 WAL 模式
            try:
                yield conn
                await conn.commit()
            except Exception as e:
                await conn.rollback()
                raise e
