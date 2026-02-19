"""
工件数据仓库
处理工件相关的数据库操作
"""
import aiosqlite
from typing import List, Optional, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ArtifactRepository:
    """工件数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化工件仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        name: str,
        type: str,
        content: str = None,
        file_path: str = None
    ) -> None:
        """创建工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO artifacts (project_id, name, type, content, file_path, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (project_id, name, type, content, file_path, datetime.now().isoformat()))

    async def get(self, artifact_id: int) -> Optional[Dict]:
        """获取工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("SELECT * FROM artifacts WHERE id = ?", (artifact_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_by_name(self, project_id: str, name: str) -> Optional[Dict]:
        """根据项目ID和文件名获取工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "SELECT * FROM artifacts WHERE project_id = ? AND name = ? ORDER BY created_at DESC LIMIT 1",
                (project_id, name)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def list(self, project_id: str = None, type: str = None) -> List[Dict]:
        """列出工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "SELECT * FROM artifacts"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if type:
                    query += " AND type = ?"
                    params.append(type)
            elif type:
                query += " WHERE type = ?"
                params.append(type)

            query += " ORDER BY created_at DESC"

            await cursor.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def update(
        self,
        project_id: str,
        name: str,
        content: str = None,
        file_path: str = None
    ) -> None:
        """更新工件（基于项目ID和文件名）"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            updates = []
            params = []

            if content is not None:
                updates.append("content = ?")
                params.append(content)

            if file_path is not None:
                updates.append("file_path = ?")
                params.append(file_path)

            if updates:
                params.extend([project_id, name])
                await cursor.execute(
                    f"UPDATE artifacts SET {', '.join(updates)} WHERE project_id = ? AND name = ?",
                    params
                )

    async def delete(self, artifact_id: int) -> None:
        """删除工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM artifacts WHERE id = ?", (artifact_id,))

    async def delete_batch(self, project_id: str = None, type: str = None) -> None:
        """批量删除工件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "DELETE FROM artifacts"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if type:
                    query += " AND type = ?"
                    params.append(type)
            elif type:
                query += " WHERE type = ?"
                params.append(type)

            await cursor.execute(query, params)
