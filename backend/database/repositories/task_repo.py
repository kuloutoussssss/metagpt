"""
任务数据仓库
处理任务相关的数据库操作
"""
import sqlite3
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class TaskRepository:
    """任务数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化任务仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        project_id: str,
        name: str,
        agent_name: str,
        agent_role: str,
        status: str = "pending"
    ) -> None:
        """创建任务"""
        async with self.conn_mgr.get_connection() as conn:
            await conn.execute("""
                INSERT INTO tasks (project_id, name, agent_name, agent_role, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (project_id, name, agent_name, agent_role, status, datetime.now().isoformat()))

    async def get(self, task_id: int) -> Optional[Dict]:
        """获取任务"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def list(self, project_id: str = None, status: str = None) -> List[Dict]:
        """列出任务"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "SELECT * FROM tasks"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if status:
                    query += " AND status = ?"
                    params.append(status)
            elif status:
                query += " WHERE status = ?"
                params.append(status)

            query += " ORDER BY created_at ASC"

            await cursor.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def list_batch(self, project_ids: List[str]) -> Dict[str, List[Dict]]:
        """批量获取多个项目的任务，避免N+1查询问题"""
        if not project_ids:
            return {}

        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            placeholders = ",".join(["?"] * len(project_ids))
            await cursor.execute(f"""
                SELECT * FROM tasks
                WHERE project_id IN ({placeholders})
                ORDER BY project_id, created_at ASC
            """, project_ids)
            rows = await cursor.fetchall()

            # 按project_id分组
            tasks_by_project = {}
            for row in rows:
                task_dict = dict(row)
                pid = task_dict['project_id']
                if pid not in tasks_by_project:
                    tasks_by_project[pid] = []
                tasks_by_project[pid].append(task_dict)

            return tasks_by_project

    async def update_status(
        self,
        task_id: int,
        status: str,
        current_task: str = None,
        progress: float = None,
        error_message: str = None
    ) -> None:
        """更新任务状态"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            if status == "working" and not current_task:
                current_task = "开始执行"

            await cursor.execute("""
                UPDATE tasks
                SET status = ?, current_task = ?, progress = ?, error_message = ?,
                    started_at = CASE WHEN ? = 'working' AND started_at IS NULL THEN ? ELSE started_at END,
                    completed_at = CASE WHEN ? = 'completed' AND completed_at IS NULL THEN ? ELSE completed_at END
                WHERE id = ?
            """, (
                status, current_task, progress, error_message,
                status, datetime.now().isoformat(),
                status, datetime.now().isoformat(),
                task_id
            ))

    async def update_status_batch(
        self,
        task_ids: List[int],
        status: str,
        progress: float = None
    ) -> None:
        """批量更新任务状态"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            placeholders = ",".join(["?"] * len(task_ids))
            if progress is not None:
                await cursor.execute(f"""
                    UPDATE tasks
                    SET status = ?, progress = ?
                    WHERE id IN ({placeholders})
                """, [status, progress] + task_ids)
            else:
                await cursor.execute(f"""
                    UPDATE tasks
                    SET status = ?
                    WHERE id IN ({placeholders})
                """, [status] + task_ids)

    async def delete(self, task_id: int) -> None:
        """删除任务"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    async def delete_batch(self, project_id: str = None, status: str = None) -> None:
        """批量删除任务"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            query = "DELETE FROM tasks"
            params = []

            if project_id:
                query += " WHERE project_id = ?"
                params.append(project_id)

                if status:
                    query += " AND status = ?"
                    params.append(status)
            elif status:
                query += " WHERE status = ?"
                params.append(status)

            await cursor.execute(query, params)

    async def reset_by_mode(self, task_ids: List[int], mode: str = "full") -> int:
        """批量按模式重置任务"""
        if not task_ids or not isinstance(task_ids, list):
            return 0

        if mode not in ["full", "continue", "smart", "basic"]:
            logger.warning(f"无效的重试模式: {mode}，使用默认模式 'full'")
            mode = "full"

        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            reset_count = 0
            placeholders = ",".join(["?"] * len(task_ids))

            await cursor.execute(f"SELECT id, status, started_at FROM tasks WHERE id IN ({placeholders})", task_ids)
            tasks = await cursor.fetchall()

            for task in tasks:
                task_id = task["id"]
                status = task["status"]
                started_at = task["started_at"]

                should_reset = False

                if mode == "full":
                    should_reset = True
                elif mode == "continue":
                    should_reset = (status in ["pending", "idle", "error"])
                elif mode == "smart":
                    if status in ["pending", "idle", "error"]:
                        should_reset = True
                    elif status == "working" and started_at:
                        started_time = datetime.fromisoformat(started_at)
                        if datetime.now() - started_time > timedelta(minutes=10):
                            should_reset = True
                elif mode == "basic":
                    should_reset = (status in ["error", "completed"])

                if should_reset:
                    await cursor.execute("""
                        UPDATE tasks
                        SET status = 'pending',
                            current_task = NULL,
                            progress = 0.0,
                            started_at = NULL,
                            completed_at = NULL,
                            error_message = NULL
                        WHERE id = ?
                    """, (task_id,))
                    reset_count += 1

            return reset_count
