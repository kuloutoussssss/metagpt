"""
日志数据仓库
处理日志相关的数据库操作
"""
import aiosqlite
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LogRepository:
    """日志数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化日志仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        level: str,
        message: str
    ) -> None:
        """创建日志"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO logs (project_id, level, message, created_at)
                VALUES (?, ?, ?, ?)
            """, (project_id, level, message, datetime.now().isoformat()))

    async def list(
        self,
        project_id: str = None,
        level: str = None,
        limit: int = None
    ) -> List[Dict]:
        """列出日志"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "SELECT * FROM logs"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if level:
                    query += " AND level = ?"
                    params.append(level)
            elif level:
                query += " WHERE level = ?"
                params.append(level)

            query += " ORDER BY created_at DESC"

            if limit:
                query += " LIMIT ?"
                params.append(limit)

            await cursor.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def delete(self, project_id: str = None, before_date: str = None) -> None:
        """删除日志"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "DELETE FROM logs"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if before_date:
                    query += " AND created_at < ?"
                    params.append(before_date)
            elif before_date:
                query += " WHERE created_at < ?"
                params.append(before_date)

            await cursor.execute(query, params)

    async def cleanup_dirty_logs(self, pattern: str = r"^[\u4e00-\u9fa5]{2,4}$") -> int:
        """
        清理脏数据日志（匹配简单中文名的日志）

        Args:
            pattern: 正则表达式模式，默认匹配2-4个中文字符

        Returns:
            删除的日志数量
        """
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            # 使用 REGEXP 过滤（SQLite 需要加载 regexp 扩展）
            # 这里使用 LIKE 作为替代方案，匹配2-4个字符的中文
            # 由于 SQLite 默认不支持正则，我们使用 Python 端过滤
            await cursor.execute("SELECT id, message FROM logs")
            rows = await cursor.fetchall()

            import re
            dirty_ids = []
            for row in rows:
                message = row['message']
                if message and re.match(pattern, message.strip()):
                    dirty_ids.append(row['id'])

            if dirty_ids:
                placeholders = ','.join('?' * len(dirty_ids))
                await cursor.execute(f"DELETE FROM logs WHERE id IN ({placeholders})", dirty_ids)

            return len(dirty_ids)
