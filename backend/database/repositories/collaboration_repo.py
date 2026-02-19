"""
协作系统数据仓库
管理多项目协作和资源共享
"""
import aiosqlite
from typing import List, Optional


class CollaborationRepository:
    """协作系统数据仓库"""

    def __init__(self, connection_manager):
        self.conn_mgr = connection_manager

    async def share_resources(
        self,
        project_id: str,
        target_project_ids: List[str],
        share_type: str,
        items: Optional[List[int]] = None,
        shared_by: str = ""
    ) -> int:
        """分享资源到其他项目"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            count = 0

            for target_id in target_project_ids:
                if items:
                    # 分享指定资源
                    for item_id in items:
                        await cursor.execute("""
                            INSERT INTO shared_resources
                            (source_project_id, target_project_id, resource_type, resource_id, shared_by)
                            VALUES (?, ?, ?, ?, ?)
                        """, (project_id, target_id, share_type, item_id, shared_by))
                        count += 1
                else:
                    # 分享所有资源
                    if share_type == 'knowledge':
                        await cursor.execute("""
                            INSERT INTO shared_resources
                            (source_project_id, target_project_id, resource_type, resource_id, shared_by)
                            SELECT ?, ?, 'knowledge', id, ?
                            FROM knowledge_items WHERE project_id = ?
                        """, (project_id, target_id, shared_by, project_id))
                        count += cursor.rowcount
                    elif share_type == 'memory':
                        await cursor.execute("""
                            INSERT INTO shared_resources
                            (source_project_id, target_project_id, resource_type, resource_id, shared_by)
                            SELECT ?, ?, 'memory', id, ?
                            FROM agent_memories WHERE project_id = ?
                        """, (project_id, target_id, shared_by, project_id))
                        count += cursor.rowcount

            return count

    async def get_shared_resources(
        self,
        project_id: str,
        share_type: Optional[str] = None
    ) -> List[dict]:
        """获取项目共享的资源"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            query = """
                SELECT sr.*,
                       CASE sr.resource_type
                           WHEN 'knowledge' THEN (SELECT title FROM knowledge_items WHERE id = sr.resource_id)
                           WHEN 'memory' THEN (SELECT memory_key FROM agent_memories WHERE id = sr.resource_id)
                       END as resource_title
                FROM shared_resources sr
                WHERE target_project_id = ?
            """
            params = [project_id]

            if share_type:
                query += " AND resource_type = ?"
                params.append(share_type)

            query += " ORDER BY shared_at DESC"

            await cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in await cursor.fetchall()]

    async def add_collaborators(
        self,
        project_id: str,
        collaborator_ids: List[str],
        permissions: List[str],
        added_by: str = ""
    ) -> int:
        """添加协作者"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            count = 0

            for user_id in collaborator_ids:
                try:
                    await cursor.execute("""
                        INSERT INTO collaborators
                        (project_id, user_id, permissions, added_by)
                        VALUES (?, ?, ?, ?)
                    """, (project_id, user_id, ','.join(permissions), added_by))
                    count += 1
                except aiosqlite.IntegrityError:
                    # 协作者已存在，更新权限
                    await cursor.execute("""
                        UPDATE collaborators
                        SET permissions = ?, added_by = ?
                        WHERE project_id = ? AND user_id = ?
                    """, (','.join(permissions), added_by, project_id, user_id))
                    count += 1

            return count

    async def get_collaborators(self, project_id: str) -> List[dict]:
        """获取协作者列表"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM collaborators
                WHERE project_id = ?
                ORDER BY added_at DESC
            """, (project_id,))
            columns = [description[0] for description in cursor.description]
            results = []
            for row in await cursor.fetchall():
                result = dict(zip(columns, row))
                # 将权限字符串转换为列表
                if result.get('permissions'):
                    result['permissions'] = result['permissions'].split(',')
                results.append(result)
            return results

    async def remove_collaborator(self, project_id: str, user_id: str):
        """移除协作者"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                DELETE FROM collaborators
                WHERE project_id = ? AND user_id = ?
            """, (project_id, user_id))
