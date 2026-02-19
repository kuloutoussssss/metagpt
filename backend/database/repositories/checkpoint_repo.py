"""
检查点数据仓库
处理项目检查点相关的数据库操作
"""
import aiosqlite
from typing import List, Optional, Dict
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)


class CheckpointRepository:
    """检查点数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化检查点仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        checkpoint_name: str,
        completed_agents: list,
        current_agent_index: int,
        project_status: str,
        snapshot_data: dict = None
    ) -> None:
        """
        创建项目检查点

        Args:
            project_id: 项目ID
            checkpoint_name: 检查点名称
            completed_agents: 已完成的Agent列表
            current_agent_index: 当前Agent索引
            project_status: 项目状态
            snapshot_data: 快照数据（JSON字符串）
        """
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO project_checkpoints
                (project_id, checkpoint_name, completed_agents, current_agent_index, project_status, snapshot_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                project_id,
                checkpoint_name,
                json.dumps(completed_agents),
                current_agent_index,
                project_status,
                json.dumps(snapshot_data) if snapshot_data else None,
                datetime.now().isoformat()
            ))

    async def get_latest(self, project_id: str) -> Optional[Dict]:
        """获取最新的检查点"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM project_checkpoints
                WHERE project_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (project_id,))
            row = await cursor.fetchone()
            if row:
                result = dict(row)
                if result["completed_agents"]:
                    result["completed_agents"] = json.loads(result["completed_agents"])
                if result["snapshot_data"]:
                    result["snapshot_data"] = json.loads(result["snapshot_data"])
                return result
            return None

    async def list(self, project_id: str) -> List[Dict]:
        """列出所有检查点"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM project_checkpoints
                WHERE project_id = ?
                ORDER BY created_at DESC
            """, (project_id,))
            results = []
            for row in await cursor.fetchall():
                result = dict(row)
                if result["completed_agents"]:
                    result["completed_agents"] = json.loads(result["completed_agents"])
                if result["snapshot_data"]:
                    result["snapshot_data"] = json.loads(result["snapshot_data"])
                results.append(result)
            return results

    async def delete(self, checkpoint_id: int) -> None:
        """删除检查点"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM project_checkpoints WHERE id = ?", (checkpoint_id,))

    async def delete_by_project(self, project_id: str) -> None:
        """删除项目的所有检查点"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM project_checkpoints WHERE project_id = ?", (project_id,))
