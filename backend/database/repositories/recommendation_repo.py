"""
推荐系统数据仓库
基于记忆和知识提供智能推荐
"""
import aiosqlite
from typing import List, Optional


class RecommendationRepository:
    """推荐系统数据仓库"""

    def __init__(self, connection_manager):
        self.conn_mgr = connection_manager

    async def recommend_knowledge(
        self,
        project_id: str,
        agent_name: Optional[str] = None,
        context: Optional[str] = None,
        task_type: Optional[str] = None,
        limit: int = 5
    ) -> List[dict]:
        """推荐相关知识"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 基础查询
            query = """
                SELECT * FROM knowledge_items
                WHERE project_id = ?
            """
            params = [project_id]

            # 添加上下文关键词匹配
            if context:
                keywords = context.split()[:5]  # 取前5个关键词
                for keyword in keywords:
                    query += " AND (title LIKE ? OR content LIKE ?)"
                    params.extend([f"%{keyword}%", f"%{keyword}%"])

            # 按更新时间排序
            query += " ORDER BY updated_at DESC LIMIT ?"
            params.append(limit)

            await cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in await cursor.fetchall()]

    async def recommend_memories(
        self,
        project_id: str,
        agent_name: Optional[str] = None,
        context: Optional[str] = None,
        task_type: Optional[str] = None,
        limit: int = 5
    ) -> List[dict]:
        """推荐相关记忆"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 基础查询
            query = """
                SELECT * FROM agent_memories
                WHERE project_id = ?
            """
            params = [project_id]

            # 按Agent筛选
            if agent_name:
                query += " AND agent_name = ?"
                params.append(agent_name)

            # 添加上下文匹配
            if context:
                keywords = context.split()[:5]
                for keyword in keywords:
                    query += " AND (memory_key LIKE ? OR memory_value LIKE ?)"
                    params.extend([f"%{keyword}%", f"%{keyword}%"])

            # 按重要性和访问次数排序
            query += " ORDER BY importance DESC, access_count DESC LIMIT ?"
            params.append(limit)

            await cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in await cursor.fetchall()]

    async def recommend_similar_projects(
        self,
        project_id: str,
        limit: int = 5
    ) -> List[dict]:
        """推荐相似项目"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 获取当前项目信息
            await cursor.execute("""
                SELECT tech_stack, project_type, requirement
                FROM projects
                WHERE id = ?
            """, (project_id,))

            current_project = await cursor.fetchone()
            if not current_project:
                return []

            tech_stack, project_type, requirement = current_project

            # 查找相似项目
            query = """
                SELECT * FROM projects
                WHERE id != ?
                AND project_type = ?
                AND id NOT IN (
                    SELECT DISTINCT id FROM projects
                    WHERE status = 'deleted'
                )
            """
            params = [project_id, project_type]

            # 添加技术栈匹配
            if tech_stack:
                tech_keywords = tech_stack.split(',')
                for tech in tech_keywords[:3]:
                    query += " AND tech_stack LIKE ?"
                    params.append(f"%{tech.strip()}%")

            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)

            await cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in await cursor.fetchall()]
