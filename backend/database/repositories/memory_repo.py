"""
记忆数据仓库
处理Agent记忆相关的数据库操作
"""
import sqlite3
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class MemoryRepository:
    """记忆数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化记忆仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        agent_name: str,
        agent_role: str,
        memory_type: str,
        memory_key: str,
        memory_value: str,
        importance: int = 5
    ) -> None:
        """
        创建Agent记忆

        Args:
            project_id: 项目ID
            agent_name: Agent名称
            agent_role: Agent角色
            memory_type: 记忆类型 (context/experience/decision/preference)
            memory_key: 记忆键
            memory_value: 记忆值
            importance: 重要性 1-10
        """
        async with self.conn_mgr.get_connection() as conn:
            now = datetime.now().isoformat()
            await conn.execute("""
                INSERT INTO agent_memories
                (project_id, agent_name, agent_role, memory_type, memory_key, memory_value, importance, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (project_id, agent_name, agent_role, memory_type, memory_key, memory_value, importance, now, now))

    async def get(
        self,
        project_id: str = None,
        agent_name: str = None,
        memory_type: str = None,
        memory_key: str = None,
        limit: int = None,
        offset: int = 0
    ) -> List[Dict]:
        """
        获取Agent记忆（支持分页）

        Args:
            project_id: 项目ID (可选)
            agent_name: Agent名称 (可选)
            memory_type: 记忆类型 (可选)
            memory_key: 记忆键 (可选)
            limit: 返回数量限制 (可选)
            offset: 偏移量 (可选，默认为0)

        Returns:
            记忆列表
        """
        async with self.conn_mgr.get_connection() as conn:
            query = "SELECT * FROM agent_memories"
            params = []

            conditions = []
            if project_id:
                conditions.append("project_id = ?")
                params.append(project_id)
            if agent_name:
                conditions.append("agent_name = ?")
                params.append(agent_name)
            if memory_type:
                conditions.append("memory_type = ?")
                params.append(memory_type)
            if memory_key:
                conditions.append("memory_key = ?")
                params.append(memory_key)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY importance DESC, last_accessed DESC"

            if limit:
                query += " LIMIT ? OFFSET ?"
                params.extend([limit, offset])

            cursor = await conn.execute(query, params)
            return [dict(row) for row in await cursor.fetchall()]

    async def update_access(self, memory_id: int) -> None:
        """更新记忆访问计数和时间"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                UPDATE agent_memories
                SET access_count = access_count + 1, last_accessed = ?
                WHERE id = ?
            """, (datetime.now().isoformat(), memory_id))

    async def calculate_score(self, memory_id: int) -> float:
        """
        计算记忆智能评分

        评分因素：
        - 访问频次 (30%)
        - 时间衰减 (25%)
        - 重要性 (25%)
        - 最近访问 (20%)

        Returns:
            评分 (0-1)
        """
        async with self.conn_mgr.get_connection() as conn:
            async with conn.execute("SELECT * FROM agent_memories WHERE id = ?", (memory_id,)) as cursor:
                row = await cursor.fetchone()

                if not row:
                    return 0.0

                memory = dict(row)

            # 1. 访问频次评分 (0-1)
            # 假设最大访问次数为100
            access_score = min(memory["access_count"] / 100.0, 1.0) * 0.3

            # 2. 时间衰减评分 (0-1)
            # 30天内创建的记忆得满分，超过90天得0分
            created_time = datetime.fromisoformat(memory["created_at"])
            days_since_creation = (datetime.now() - created_time).days
            time_score = max(0, 1 - (days_since_creation - 30) / 60) * 0.25

            # 3. 重要性评分 (0-1)
            # importance 是1-10，归一化到0-1
            importance_score = (memory["importance"] / 10.0) * 0.25

            # 4. 最近访问评分 (0-1)
            # 7天内访问过得满分，超过30天得0分
            if memory["last_accessed"]:
                last_accessed_time = datetime.fromisoformat(memory["last_accessed"])
                days_since_accessed = (datetime.now() - last_accessed_time).days
                recent_access_score = max(0, 1 - (days_since_accessed - 7) / 23) * 0.2
            else:
                recent_access_score = 0.0

            total_score = access_score + time_score + importance_score + recent_access_score
            return round(total_score, 4)

    async def get_with_scores(
        self,
        project_id: str = None,
        agent_name: str = None,
        memory_type: str = None,
        limit: int = None
    ) -> List[Dict]:
        """
        获取带智能评分的记忆

        Args:
            project_id: 项目ID (可选)
            agent_name: Agent名称 (可选)
            memory_type: 记忆类型 (可选)
            limit: 返回数量限制 (可选)

        Returns:
            带智能评分的记忆列表
        """
        memories = await self.get(
            project_id=project_id,
            agent_name=agent_name,
            memory_type=memory_type,
            limit=limit
        )

        # 为每个记忆计算智能评分
        for memory in memories:
            memory["intelligent_score"] = await self.calculate_score(memory["id"])

        # 按智能评分排序
        memories.sort(key=lambda x: x["intelligent_score"], reverse=True)

        return memories

    async def update_importance_auto(self) -> int:
        """
        自动更新记忆重要性

        根据访问频次和时间衰减自动调整重要性

        Returns:
            更新的记录数
        """
        async with self.conn_mgr.get_connection() as conn:
            # 获取所有记忆
            async with conn.execute("SELECT id, access_count, importance, created_at FROM agent_memories") as cursor:
                memories = await cursor.fetchall()

            updated_count = 0

            for memory in memories:
                memory_id = memory["id"]
                access_count = memory["access_count"]
                current_importance = memory["importance"]
                created_at = datetime.fromisoformat(memory["created_at"])

                # 访问次数 > 10，提升重要性
                if access_count > 10 and current_importance < 10:
                    new_importance = min(10, current_importance + 1)
                    await conn.execute("""
                        UPDATE agent_memories
                        SET importance = ?
                        WHERE id = ?
                    """, (new_importance, memory_id))
                    updated_count += 1

                # 长时间未访问 (>60天)，降低重要性
                days_since_creation = (datetime.now() - created_at).days
                if days_since_creation > 60 and access_count < 5 and current_importance > 1:
                    new_importance = max(1, current_importance - 1)
                    await conn.execute("""
                        UPDATE agent_memories
                        SET importance = ?
                        WHERE id = ?
                    """, (new_importance, memory_id))
                    updated_count += 1

            return updated_count

    async def delete(self, memory_id: int) -> None:
        """删除记忆"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("DELETE FROM agent_memories WHERE id = ?", (memory_id,))

    async def delete_by_project(self, project_id: str) -> None:
        """删除项目的所有记忆"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("DELETE FROM agent_memories WHERE project_id = ?", (project_id,))

    async def cleanup_old(self, days_threshold: int = 90, min_score: float = 0.1) -> int:
        """
        清理低分度的旧记忆

        Args:
            days_threshold: 创建超过多少天的记忆
            min_score: 最小智能评分阈值

        Returns:
            删除的记录数
        """
        threshold_date = (datetime.now() - timedelta(days=days_threshold)).isoformat()

        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 计算要删除的记忆
            to_delete = []
            await cursor.execute("SELECT id FROM agent_memories WHERE created_at < ?", (threshold_date,))
            rows = await cursor.fetchall()

            for row in rows:
                memory_id = row["id"]
                score = await self.calculate_score(memory_id)
                if score < min_score:
                    to_delete.append(memory_id)

            # 批量删除
            if to_delete:
                placeholders = ",".join(["?"] * len(to_delete))
                await cursor.execute(f"DELETE FROM agent_memories WHERE id IN ({placeholders})", to_delete)

            return len(to_delete)
