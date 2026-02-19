"""
共享上下文数据仓库
处理共享上下文相关的数据库操作
"""
import aiosqlite
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SharedContextRepository:
    """共享上下文数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化共享上下文仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        context_key: str,
        context_value: str,
        updated_by: str
    ) -> None:
        """创建共享上下文"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT OR REPLACE INTO shared_contexts
                (project_id, context_key, context_value, updated_by, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (project_id, context_key, context_value, updated_by, datetime.now().isoformat()))

    async def get(
        self,
        project_id: str,
        context_key: str = None
    ) -> List[Dict]:
        """获取共享上下文"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "SELECT * FROM shared_contexts WHERE project_id = ?"
            params = [project_id]

            if context_key:
                query += " AND context_key = ?"
                params.append(context_key)

            await cursor.execute(query, params)
            return [dict(row) for row in await cursor.fetchall()]

    async def update(
        self,
        project_id: str,
        context_key: str,
        context_value: str,
        updated_by: str
    ) -> None:
        """更新共享上下文"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                UPDATE shared_contexts
                SET context_value = ?, updated_by = ?, updated_at = ?
                WHERE project_id = ? AND context_key = ?
            """, (context_value, updated_by, datetime.now().isoformat(), project_id, context_key))

    async def delete_by_project(self, project_id: str) -> None:
        """删除项目的共享上下文"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM shared_contexts WHERE project_id = ?", (project_id,))
