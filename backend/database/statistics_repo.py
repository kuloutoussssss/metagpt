"""
统计数据仓库
处理统计数据相关的数据库操作
"""
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class StatisticsRepository:
    """统计数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化统计仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def get(self) -> Dict[str, Any]:
        """获取统计信息"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 项目统计
            await cursor.execute("SELECT COUNT(*) FROM projects")
            total_projects = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM projects WHERE status = 'completed'")
            completed_projects = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM projects WHERE status = 'processing'")
            processing_projects = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM projects WHERE status = 'error'")
            error_projects = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM projects WHERE status = 'pending'")
            pending_projects = cursor.fetchone()[0]

            # 任务统计
            await cursor.execute("SELECT COUNT(*) FROM tasks")
            total_tasks = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'completed'")
            completed_tasks = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'working'")
            working_tasks = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'error'")
            error_tasks = cursor.fetchone()[0]

            await cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'pending'")
            pending_tasks = cursor.fetchone()[0]

            return {
                "projects": {
                    "total": total_projects,
                    "completed": completed_projects,
                    "processing": processing_projects,
                    "error": error_projects,
                    "pending": pending_projects
                },
                "tasks": {
                    "total": total_tasks,
                    "completed": completed_tasks,
                    "working": working_tasks,
                    "error": error_tasks,
                    "pending": pending_tasks
                }
            }
