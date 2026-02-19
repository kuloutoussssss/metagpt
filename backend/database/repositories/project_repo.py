"""
项目数据仓库
处理项目相关的数据库操作
"""
import sqlite3
from typing import List, Optional, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ProjectRepository:
    """项目数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化项目仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        requirement: str,
        tech_stack: str,
        project_type: str,
        status: str = "pending",
        output_path: str = None
    ) -> None:
        """创建项目"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                INSERT INTO projects (id, requirement, tech_stack, project_type, status, output_path, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (project_id, requirement, tech_stack, project_type, status, output_path, datetime.now().isoformat()))

    async def get(self, project_id: str) -> Optional[Dict]:
        """获取项目"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def list(
        self,
        status: str = None,
        limit: int = None
    ) -> List[Dict]:
        """列出项目"""
        async with self.conn_mgr.get_connection() as conn:
            query = "SELECT * FROM projects"
            params = []

            if status:
                query += " WHERE status = ?"
                params.append(status)

            query += " ORDER BY created_at DESC"

            if limit:
                query += " LIMIT ?"
                params.append(limit)

            cursor = await conn.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def update_status(
        self,
        project_id: str,
        status: str,
        progress: float = None,
        completed_at: str = None
    ) -> None:
        """更新项目状态"""
        async with self.conn_mgr.get_connection() as conn:
            if completed_at:
                await conn.execute("""
                    UPDATE projects
                    SET status = ?, progress = ?, completed_at = ?
                    WHERE id = ?
                """, (status, progress, completed_at, project_id))
            else:
                await conn.execute("""
                    UPDATE projects
                    SET status = ?, progress = ?
                    WHERE id = ?
                """, (status, progress, project_id))

    async def update_requirement(
        self,
        project_id: str,
        requirement: str
    ) -> None:
        """更新项目需求"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                UPDATE projects
                SET requirement = ?
                WHERE id = ?
            """, (requirement, project_id))

    async def delete(self, project_id: str) -> None:
        """删除项目"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))

    async def delete_batch(self, project_ids: List[str]) -> None:
        """批量删除项目"""
        async with self.conn_mgr.get_connection() as conn:
            placeholders = ",".join(["?"] * len(project_ids))
            await conn.execute(f"DELETE FROM projects WHERE id IN ({placeholders})", project_ids)
