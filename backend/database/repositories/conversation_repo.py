"""
对话数据仓库
处理Agent对话相关的数据库操作
"""
import aiosqlite
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ConversationRepository:
    """对话数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化对话仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        agent_name: str,
        agent_role: str,
        turn_id: int,
        role: str,
        content: str,
        tokens: int = 0
    ) -> None:
        """
        创建对话记录

        Args:
            project_id: 项目ID
            agent_name: Agent名称
            agent_role: Agent角色
            turn_id: 对话轮次
            role: 角色 (user/assistant/system)
            content: 内容
            tokens: Token数量
        """
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO agent_conversations
                (project_id, agent_name, agent_role, turn_id, role, content, tokens, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (project_id, agent_name, agent_role, turn_id, role, content, tokens, datetime.now().isoformat()))

    async def get(
        self,
        project_id: str,
        agent_name: str = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        获取对话历史

        Args:
            project_id: 项目ID
            agent_name: Agent名称 (可选)
            limit: 返回数量限制

        Returns:
            对话列表
        """
        async with self.conn_mgr.get_connection() as conn:
            query = "SELECT * FROM agent_conversations WHERE project_id = ?"
            params = [project_id]

            if agent_name:
                query += " AND agent_name = ?"
                params.append(agent_name)

            query += " ORDER BY turn_id ASC LIMIT ?"
            params.append(limit)

            cursor = await conn.execute(query, params)
            return [dict(row) for row in await cursor.fetchall()]

    async def delete_by_project(self, project_id: str) -> None:
        """删除项目的对话历史"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("DELETE FROM agent_conversations WHERE project_id = ?", (project_id,))
