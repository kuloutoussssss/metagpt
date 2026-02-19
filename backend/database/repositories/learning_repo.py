"""
经验学习数据仓库
处理Agent经验学习相关的数据库操作
"""
import sqlite3
from typing import List, Optional, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LearningRepository:
    """经验学习数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化经验学习仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        agent_name: str,
        agent_role: str,
        learning_type: str,
        context_pattern: str,
        lesson: str,
        effectiveness_score: float = 0.0
    ) -> None:
        """
        创建经验学习

        Args:
            agent_name: Agent名称
            agent_role: Agent角色
            learning_type: 学习类型 (success_pattern/error_avoidance/best_practice)
            context_pattern: 上下文模式
            lesson: 学到的教训
            effectiveness_score: 有效性得分 0-1
        """
        async with self.conn_mgr.get_connection() as conn:
            now = datetime.now().isoformat()
            await conn.execute("""
                INSERT INTO agent_learnings
                (agent_name, agent_role, learning_type, context_pattern, lesson, effectiveness_score, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (agent_name, agent_role, learning_type, context_pattern, lesson, effectiveness_score, now, now))

    async def get(
        self,
        agent_name: str = None,
        learning_type: str = None,
        limit: int = None
    ) -> List[Dict]:
        """
        获取经验学习

        Args:
            agent_name: Agent名称 (可选)
            learning_type: 学习类型 (可选)
            limit: 返回数量限制 (可选)

        Returns:
            学习列表
        """
        async with self.conn_mgr.get_connection() as conn:
            query = "SELECT * FROM agent_learnings"
            params = []

            conditions = []
            if agent_name:
                conditions.append("agent_name = ?")
                params.append(agent_name)
            if learning_type:
                conditions.append("learning_type = ?")
                params.append(learning_type)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY effectiveness_score DESC, usage_count DESC"

            if limit:
                query += " LIMIT ?"
                params.append(limit)

            cursor = await conn.execute(query, params)
            return [dict(row) for row in await cursor.fetchall()]

    async def update_usage(self, learning_id: int) -> None:
        """更新学习使用计数"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                UPDATE agent_learnings
                SET usage_count = usage_count + 1, updated_at = ?
                WHERE id = ?
            """, (datetime.now().isoformat(), learning_id))
