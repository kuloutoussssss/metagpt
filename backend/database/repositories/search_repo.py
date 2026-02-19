"""
高级搜索数据仓库
提供跨项目的全局搜索功能
"""
from typing import List, Optional, Dict, Any


class SearchRepository:
    """高级搜索数据仓库"""

    def __init__(self, connection_manager):
        self.conn_mgr = connection_manager
        # Tables are created by schema.py, no need to call _create_tables
        # self._create_tables()

    async def advanced_search(
        self,
        keyword: str,
        search_type: str = "all",
        project_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 20
    ) -> List[dict]:
        """执行高级搜索"""
        results = []

        # 搜索知识库
        if search_type in ["all", "knowledge"]:
            results.extend(await self._search_knowledge(
                keyword, project_id, filters, limit
            ))

        # 搜索记忆
        if search_type in ["all", "memory"]:
            results.extend(await self._search_memories(
                keyword, project_id, filters, limit
            ))

        # 搜索项目
        if search_type in ["all", "project"]:
            results.extend(await self._search_projects(
                keyword, filters, limit
            ))

        # 搜索任务
        if search_type in ["all", "task"]:
            results.extend(await self._search_tasks(
                keyword, project_id, filters, limit
            ))

        # 搜索日志
        if search_type in ["all", "log"]:
            results.extend(await self._search_logs(
                keyword, project_id, filters, limit
            ))

        # 按相关性排序
        results.sort(key=lambda x: x.get('relevance', 0), reverse=True)

        return results[:limit]

    async def _search_knowledge(
        self,
        keyword: str,
        project_id: Optional[str],
        filters: Optional[Dict[str, Any]],
        limit: int
    ) -> List[dict]:
        """搜索知识库"""
        async with self.conn_mgr.get_connection() as conn:
            query = """
            SELECT
                id, project_id, title, content, category, tags, updated_at,
                'knowledge' as result_type,
                (CASE
                    WHEN title LIKE ? THEN 10
                    WHEN content LIKE ? THEN 5
                    ELSE 1
                END) as relevance
            FROM knowledge_items
            WHERE (title LIKE ? OR content LIKE ?)
        """
            params = [
                f"%{keyword}%", f"%{keyword}%",
                f"%{keyword}%", f"%{keyword}%"
            ]

            if project_id:
                query += " AND project_id = ?"
                params.append(project_id)

            if filters and filters.get('category'):
                query += " AND category = ?"
                params.append(filters['category'])

            query += " ORDER BY relevance DESC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def _search_memories(
        self,
        keyword: str,
        project_id: Optional[str],
        filters: Optional[Dict[str, Any]],
        limit: int
    ) -> List[dict]:
        """搜索记忆"""
        async with self.conn_mgr.get_connection() as conn:
            query = """
                SELECT
                    id, project_id, agent_name, memory_key, memory_value,
                    memory_type, importance, created_at,
                    'memory' as result_type,
                    (importance * 10 +
                     CASE
                        WHEN memory_key LIKE ? THEN 5
                        WHEN memory_value LIKE ? THEN 2
                        ELSE 1
                     END) as relevance
                FROM agent_memories
                WHERE (memory_key LIKE ? OR memory_value LIKE ?)
            """
            params = [
                f"%{keyword}%", f"%{keyword}%",
                f"%{keyword}%", f"%{keyword}%"
            ]

            if project_id:
                query += " AND project_id = ?"
                params.append(project_id)

            if filters and filters.get('memory_type'):
                query += " AND memory_type = ?"
                params.append(filters['memory_type'])

            if filters and filters.get('agent_name'):
                query += " AND agent_name = ?"
                params.append(filters['agent_name'])

            query += " ORDER BY relevance DESC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def _search_projects(
        self,
        keyword: str,
        filters: Optional[Dict[str, Any]],
        limit: int
    ) -> List[dict]:
        """搜索项目"""
        async with self.conn_mgr.get_connection() as conn:
            query = """
                SELECT
                    id, requirement, tech_stack, project_type,
                    status, created_at,
                    'project' as result_type,
                    (CASE
                        WHEN id LIKE ? THEN 10
                        WHEN requirement LIKE ? THEN 5
                        WHEN tech_stack LIKE ? THEN 3
                        ELSE 1
                    END) as relevance
                FROM projects
                WHERE id NOT IN (
                    SELECT DISTINCT id FROM projects WHERE status = 'deleted'
                )
                AND (id LIKE ? OR requirement LIKE ? OR tech_stack LIKE ?)
            """
            params = [
                f"%{keyword}%", f"%{keyword}%", f"%{keyword}%",
                f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"
            ]

            if filters and filters.get('project_type'):
                query += " AND project_type = ?"
                params.append(filters['project_type'])

            if filters and filters.get('status'):
                query += " AND status = ?"
                params.append(filters['status'])

            query += " ORDER BY relevance DESC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def _search_tasks(
        self,
        keyword: str,
        project_id: Optional[str],
        filters: Optional[Dict[str, Any]],
        limit: int
    ) -> List[dict]:
        """搜索任务"""
        async with self.conn_mgr.get_connection() as conn:
            query = """
                SELECT
                    id, project_id, name, status,
                    created_at,
                    'task' as result_type,
                    (CASE
                        WHEN name LIKE ? THEN 10
                        ELSE 1
                    END) as relevance
                FROM tasks
                WHERE name LIKE ?
            """
            params = [
                f"%{keyword}%",
                f"%{keyword}%"
            ]

            if project_id:
                query += " AND project_id = ?"
                params.append(project_id)

            if filters and filters.get('status'):
                query += " AND status = ?"
                params.append(filters['status'])

            query += " ORDER BY relevance DESC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def _search_logs(
        self,
        keyword: str,
        project_id: Optional[str],
        filters: Optional[Dict[str, Any]],
        limit: int
    ) -> List[dict]:
        """搜索日志"""
        async with self.conn_mgr.get_connection() as conn:
            query = """
                SELECT
                    id, project_id, level, message, created_at,
                    'log' as result_type,
                    (CASE
                        WHEN message LIKE ? THEN 5
                        ELSE 1
                    END) as relevance
                FROM logs
                WHERE message LIKE ?
            """
            params = [f"%{keyword}%", f"%{keyword}%"]

            if project_id:
                query += " AND project_id = ?"
                params.append(project_id)

            if filters and filters.get('level'):
                query += " AND level = ?"
                params.append(filters['level'])

            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def get_search_suggestions(self, keyword: str, limit: int) -> List[str]:
        """获取搜索建议"""
        async with self.conn_mgr.get_connection() as conn:
            suggestions = set()

            # 从知识库获取建议
            cursor = await conn.execute("""
                SELECT DISTINCT title FROM knowledge_items
                WHERE title LIKE ? LIMIT ?
            """, (f"%{keyword}%", limit // 2))
            suggestions.update([row[0] for row in await cursor.fetchall()])

            # 从记忆获取建议
            cursor = await conn.execute("""
                SELECT DISTINCT memory_key FROM agent_memories
                WHERE memory_key LIKE ? LIMIT ?
            """, (f"%{keyword}%", limit // 2))
            suggestions.update([row[0] for row in await cursor.fetchall()])

            return list(suggestions)[:limit]

    async def get_search_history(self, user_id: str, limit: int) -> List[dict]:
        """获取搜索历史"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.execute("""
                SELECT * FROM search_history
                WHERE user_id = ?
                ORDER BY searched_at DESC
                LIMIT ?
            """, (user_id, limit))
            return [self._row_to_dict(row) for row in await cursor.fetchall()]

    async def save_search_history(
        self,
        user_id: str,
        keyword: str,
        search_type: str,
        result_count: int
    ):
        """保存搜索历史"""
        from datetime import datetime
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                INSERT INTO search_history
                (user_id, keyword, search_type, result_count, searched_at)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, keyword, search_type, result_count, datetime.now().isoformat()))

    async def clear_search_history(self, user_id: str):
        """清除搜索历史"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                DELETE FROM search_history WHERE user_id = ?
            """, (user_id,))

    def _row_to_dict(self, row) -> dict:
        """将数据库行转换为字典"""
        if not row:
            return {}

        # sqlite3.Row 对象可以直接转换为字典
        try:
            result = dict(row)
        except (TypeError, ValueError):
            # 如果转换失败，返回空字典
            return {}

        # 处理tags字段
        if result.get('tags') and isinstance(result['tags'], str):
            result['tags'] = result['tags'].split(',')

        return result
