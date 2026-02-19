"""
会议仓库
管理 Agent 会议记录
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import logging
import aiosqlite

logger = logging.getLogger(__name__)


class MeetingRepository:
    """会议数据仓库"""

    def __init__(self, conn_mgr):
        self.conn_mgr = conn_mgr

    async def create(
        self,
        project_id: str,
        meeting_id: str,
        topic: str,
        status: str,
        participants: List[str] = None,
        decisions: List[Dict] = None,
        summary: str = None
    ) -> None:
        """创建会议记录"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                """
                INSERT INTO agent_meetings (
                    project_id, meeting_id, topic, status, participants, decisions, summary, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    project_id,
                    meeting_id,
                    topic,
                    status,
                    json.dumps(participants) if participants else None,
                    json.dumps(decisions) if decisions else None,
                    summary,
                    datetime.now().isoformat()
                )
            )
            logger.info(f"创建会议记录: {meeting_id}")

    async def get_by_meeting_id(self, meeting_id: str) -> Optional[Dict]:
        """根据 meeting_id 获取会议"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "SELECT * FROM agent_meetings WHERE meeting_id = ?",
                (meeting_id,)
            )
            row = await cursor.fetchone()
            if row:
                return self._row_to_dict(cursor, row)
        return None

    async def list_by_project(self, project_id: str, limit: int = 50) -> List[Dict]:
        """获取项目的会议列表"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                """
                SELECT * FROM agent_meetings
                WHERE project_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (project_id, limit)
            )
            rows = await cursor.fetchall()
            return [self._row_to_dict(cursor, row) for row in rows]

    async def update_status(self, meeting_id: str, status: str) -> None:
        """更新会议状态"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "UPDATE agent_meetings SET status = ? WHERE meeting_id = ?",
                (status, meeting_id)
            )

    async def update_summary(self, meeting_id: str, summary: str) -> None:
        """更新会议总结"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "UPDATE agent_meetings SET summary = ? WHERE meeting_id = ?",
                (summary, meeting_id)
            )

    async def delete_by_meeting_id(self, meeting_id: str) -> None:
        """删除会议"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "DELETE FROM agent_meetings WHERE meeting_id = ?",
                (meeting_id,)
            )

    async def delete_by_project(self, project_id: str) -> None:
        """删除项目的所有会议"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute(
                "DELETE FROM agent_meetings WHERE project_id = ?",
                (project_id,)
            )

    def _row_to_dict(self, cursor, row) -> Dict[str, Any]:
        """将数据库行转换为字典"""
        columns = [col[0] for col in cursor.description]
        result = dict(zip(columns, row))

        # 解析 JSON 字段
        if result.get('participants'):
            try:
                result['participants'] = json.loads(result['participants'])
            except json.JSONDecodeError:
                pass

        if result.get('decisions'):
            try:
                result['decisions'] = json.loads(result['decisions'])
            except json.JSONDecodeError:
                pass

        return result
