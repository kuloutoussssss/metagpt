"""
审计日志数据仓库
处理审计日志相关的数据库操作
"""
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AuditRepository:
    """审计日志数据仓库"""

    def __init__(self, connection_manager):
        """
        初始化审计日志仓库

        Args:
            connection_manager: 数据库连接管理器
        """
        self.conn_mgr = connection_manager

    async def create(
        self,
        user_id: Optional[str],
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success"
    ) -> int:
        """
        创建审计日志

        Args:
            user_id: 用户ID
            action: 操作类型（create, update, delete, login, logout 等）
            resource_type: 资源类型（project, task, user 等）
            resource_id: 资源ID
            details: 详细信息（JSON 格式）
            ip_address: 客户端IP地址
            user_agent: 客户端User-Agent
            status: 操作状态（success, failed, error）

        Returns:
            日志ID
        """
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.execute("""
                INSERT INTO audit_logs
                (user_id, action, resource_type, resource_id, details, ip_address, user_agent, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, action, resource_type, resource_id,
                details, ip_address, user_agent, status,
                datetime.now().isoformat()
            ))
            return cursor.lastrowid

    async def get(
        self,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        获取审计日志

        Args:
            user_id: 用户ID过滤
            action: 操作类型过滤
            resource_type: 资源类型过滤
            limit: 返回数量限制
            offset: 偏移量

        Returns:
            审计日志列表
        """
        async with self.conn_mgr.get_connection() as conn:
            conditions = []
            params = []

            if user_id:
                conditions.append("user_id = ?")
                params.append(user_id)

            if action:
                conditions.append("action = ?")
                params.append(action)

            if resource_type:
                conditions.append("resource_type = ?")
                params.append(resource_type)

            where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

            cursor = await conn.execute(f"""
                SELECT * FROM audit_logs
                {where_clause}
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """, params + [limit, offset])

            return [dict(row) for row in await cursor.fetchall()]

    async def get_statistics(self, days: int = 30) -> Dict[str, Any]:
        """
        获取审计统计信息

        Args:
            days: 统计最近多少天的数据

        Returns:
            统计信息字典
        """
        async with self.conn_mgr.get_connection() as conn:
            since_date = (datetime.now() - timedelta(days=days)).isoformat()

            # 总操作数
            cursor = await conn.execute("SELECT COUNT(*) FROM audit_logs WHERE created_at >= ?", (since_date,))
            total_operations = (await cursor.fetchone())[0]

            # 按操作类型统计
            cursor = await conn.execute("""
                SELECT action, COUNT(*) as count
                FROM audit_logs
                WHERE created_at >= ?
                GROUP BY action
                ORDER BY count DESC
            """, (since_date,))
            by_action = [{"action": row["action"], "count": row["count"]} for row in await cursor.fetchall()]

            # 按用户统计
            cursor = await conn.execute("""
                SELECT user_id, COUNT(*) as count
                FROM audit_logs
                WHERE created_at >= ?
                GROUP BY user_id
                ORDER BY count DESC
                LIMIT 10
            """, (since_date,))
            by_user = [{"user_id": row["user_id"], "count": row["count"]} for row in await cursor.fetchall()]

            # 失败操作数
            cursor = await conn.execute("SELECT COUNT(*) FROM audit_logs WHERE status != 'success' AND created_at >= ?", (since_date,))
            failed_operations = (await cursor.fetchone())[0]

            return {
                "period_days": days,
                "total_operations": total_operations,
                "failed_operations": failed_operations,
                "success_rate": round((total_operations - failed_operations) / total_operations * 100, 2) if total_operations > 0 else 100,
                "by_action": by_action,
                "by_user": by_user
            }
