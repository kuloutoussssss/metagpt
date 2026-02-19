"""
知识库数据仓库
管理项目级别的知识库数据
"""
import aiosqlite
from typing import List, Optional
from datetime import datetime


class KnowledgeRepository:
    """知识库数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化知识库仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create_item(
        self,
        project_id: str,
        title: str,
        content: str,
        category: str,
        tags: List[str],
        created_by: str
    ) -> int:
        """创建知识项"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO knowledge_items
                (project_id, title, content, category, tags, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (project_id, title, content, category, ','.join(tags), created_by, datetime.now().isoformat(), datetime.now().isoformat()))
            return cursor.lastrowid

    async def get_item(self, item_id: int) -> Optional[dict]:
        """获取知识项"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM knowledge_items WHERE id = ?
            """, (item_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def search_items(
        self,
        project_id: str,
        keyword: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[dict]:
        """搜索知识项"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "SELECT * FROM knowledge_items WHERE project_id = ?"
            params = [project_id]

            if keyword:
                query += " AND (title LIKE ? OR content LIKE ?)"
                params.extend([f"%{keyword}%", f"%{keyword}%"])

            if category:
                query += " AND category = ?"
                params.append(category)

            if tags:
                tag_conditions = []
                for tag in tags:
                    tag_conditions.append("tags LIKE ?")
                    params.append(f"%{tag}%")
                query += " AND (" + " OR ".join(tag_conditions) + ")"

            query += " ORDER BY updated_at DESC LIMIT ?"
            params.append(limit)

            await cursor.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def update_item(
        self,
        item_id: int,
        title: str,
        content: str,
        category: str,
        tags: List[str],
        updated_by: str
    ):
        """更新知识项"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 保存当前版本到历史
            await cursor.execute("""
                INSERT INTO knowledge_history
                (item_id, version, title, content, category, tags, updated_by, updated_at)
                SELECT id, version, title, content, category, tags, ?, ?
                FROM knowledge_items WHERE id = ?
            """, (updated_by, datetime.now().isoformat(), item_id))

            # 更新知识项
            await cursor.execute("""
                UPDATE knowledge_items
                SET title = ?, content = ?, category = ?, tags = ?,
                    version = version + 1, updated_by = ?, updated_at = ?
                WHERE id = ?
            """, (title, content, category, ','.join(tags), updated_by, datetime.now().isoformat(), item_id))

    async def delete_item(self, item_id: int):
        """删除知识项"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM knowledge_history WHERE item_id = ?", (item_id,))
            await cursor.execute("DELETE FROM knowledge_items WHERE id = ?", (item_id,))

    async def get_categories(self, project_id: str) -> List[str]:
        """获取知识分类"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT DISTINCT category FROM knowledge_items
                WHERE project_id = ?
                ORDER BY category
            """, (project_id,))
            return [row[0] for row in await cursor.fetchall()]

    async def get_history(self, item_id: int) -> List[dict]:
        """获取知识项历史"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM knowledge_history
                WHERE item_id = ?
                ORDER BY version DESC
            """, (item_id,))
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
