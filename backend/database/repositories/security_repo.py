"""
安全增强数据仓库
管理安全审计和访问控制
"""
from typing import List, Optional
from datetime import datetime


class SecurityRepository:
    """安全增强数据仓库"""

    def __init__(self, connection_manager):
        self.conn_mgr = connection_manager
        # Tables are created by schema.py, no need to call _create_tables
        # self._create_tables()

    async def log_security_event(
        self,
        event_type: str,
        severity: str,
        description: str,
        user_id: str = None,
        ip_address: str = None,
        metadata: dict = None
    ):
        """记录安全事件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO security_events
                (event_type, severity, description, user_id, ip_address, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                event_type,
                severity,
                description,
                user_id,
                ip_address,
                str(metadata) if metadata else None
            ))
            await conn.commit()

    async def get_security_events(
        self,
        start_time: datetime,
        end_time: datetime,
        severity: str = None,
        limit: int = 50
    ) -> List[dict]:
        """获取安全事件"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            query = """
                SELECT * FROM security_events
                WHERE created_at BETWEEN ? AND ?
            """
            params = [start_time.isoformat(), end_time.isoformat()]

            if severity:
                query += " AND severity = ?"
                params.append(severity)

            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)

            await cursor.execute(query, params)
            return [self._row_to_dict(row) for row in cursor.fetchall()]

    async def get_security_summary(self) -> dict:
        """获取安全摘要"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 获取最近7天的统计
            await cursor.execute("""
                SELECT
                    COUNT(*) as total_events,
                    SUM(CASE WHEN severity = 'critical' THEN 1 ELSE 0 END) as critical_count,
                    SUM(CASE WHEN severity = 'high' THEN 1 ELSE 0 END) as high_count,
                    SUM(CASE WHEN severity = 'medium' THEN 1 ELSE 0 END) as medium_count,
                    SUM(CASE WHEN severity = 'low' THEN 1 ELSE 0 END) as low_count,
                    COUNT(DISTINCT user_id) as affected_users
                FROM security_events
                WHERE created_at >= datetime('now', '-7 days')
            """)

            summary = cursor.fetchone()
            if not summary:
                return {}

            return {
                'total_events': summary[0] or 0,
                'critical_count': summary[1] or 0,
                'high_count': summary[2] or 0,
                'medium_count': summary[3] or 0,
                'low_count': summary[4] or 0,
                'affected_users': summary[5] or 0
            }

    async def get_access_control(self, project_id: str) -> Optional[dict]:
        """获取项目访问控制"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM access_control
                WHERE project_id = ?
            """, (project_id,))

            row = cursor.fetchone()
            if not row:
                return None

            result = self._row_to_dict(row)
            # 解析allowed_users
            if result.get('allowed_users'):
                result['allowed_users'] = result['allowed_users'].split(',')
            return result

    async def set_access_control(
        self,
        project_id: str,
        access_level: str,
        allowed_users: List[str],
        updated_by: str
    ):
        """设置项目访问控制"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT OR REPLACE INTO access_control
                (project_id, access_level, allowed_users, updated_by)
                VALUES (?, ?, ?, ?)
            """, (
                project_id,
                access_level,
                ','.join(allowed_users) if allowed_users else None,
                updated_by
            ))
            await conn.commit()

    async def check_access(
        self,
        project_id: str,
        user_id: str
    ) -> bool:
        """检查用户是否有项目访问权限"""
        access_control = await self.get_access_control(project_id)

        if not access_control:
            # 没有设置访问控制，默认允许访问
            return True

        if access_control['access_level'] == 'public':
            return True

        if access_control['access_level'] == 'private':
            allowed_users = access_control.get('allowed_users', [])
            return user_id in allowed_users

        return False

    def _row_to_dict(self, row) -> dict:
        """将数据库行转换为字典"""
        if not row:
            return {}

        columns = [description[0] for description in row.cursor.description]
        result = dict(zip(columns, row))

        # 解析metadata
        if result.get('metadata'):
            try:
                import json
                result['metadata'] = json.loads(result['metadata'])
            except:
                pass

        return result
