"""
性能监控数据仓库
管理系统性能指标和监控数据
"""
from typing import List, Optional
from datetime import datetime


class PerformanceRepository:
    """性能监控数据仓库"""

    def __init__(self, connection_manager):
        self.conn_mgr = connection_manager
        # Tables are created by schema.py, no need to call _create_tables
        # self._create_tables()

    async def collect_metrics(self) -> dict:
        """收集当前性能指标"""
        try:
            import psutil

            metrics = {
                'cpu_usage': psutil.cpu_percent(interval=1),
                'memory_usage': psutil.virtual_memory().percent,
                'disk_usage': psutil.disk_usage('/').percent,
                'active_connections': len(psutil.net_connections()),
                'error_rate': 0.0  # 需要从日志中计算
            }

            # 保存到数据库
            async with self.conn_mgr.get_connection() as conn:
                cursor = await conn.cursor()
                await cursor.execute("""
                    INSERT INTO performance_metrics
                    (cpu_usage, memory_usage, disk_usage, active_connections, error_rate)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    metrics['cpu_usage'],
                    metrics['memory_usage'],
                    metrics['disk_usage'],
                    metrics['active_connections'],
                    metrics['error_rate']
                ))
                await conn.commit()

            return metrics
        except Exception as e:
            print(f"收集性能指标失败: {str(e)}")
            return {}

    async def get_performance_metrics(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[dict]:
        """获取性能指标"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM performance_metrics
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp DESC
            """, (start_time.isoformat(), end_time.isoformat()))

            return [self._row_to_dict(row) for row in cursor.fetchall()]

    async def get_performance_summary(self) -> dict:
        """获取性能摘要"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()

            # 获取最近24小时的指标
            await cursor.execute("""
                SELECT
                    AVG(cpu_usage) as avg_cpu,
                    MAX(cpu_usage) as max_cpu,
                    AVG(memory_usage) as avg_memory,
                    MAX(memory_usage) as max_memory,
                    AVG(disk_usage) as avg_disk,
                    MAX(disk_usage) as max_disk,
                    AVG(api_response_time) as avg_response_time,
                    MAX(api_response_time) as max_response_time,
                    AVG(error_rate) as avg_error_rate,
                    COUNT(*) as sample_count
                FROM performance_metrics
                WHERE timestamp >= datetime('now', '-24 hours')
            """)

            summary = cursor.fetchone()
            if not summary:
                return {}

            return {
                'avg_cpu': summary[0] or 0,
                'max_cpu': summary[1] or 0,
                'avg_memory': summary[2] or 0,
                'max_memory': summary[3] or 0,
                'avg_disk': summary[4] or 0,
                'max_disk': summary[5] or 0,
                'avg_response_time': summary[6] or 0,
                'max_response_time': summary[7] or 0,
                'avg_error_rate': summary[8] or 0,
                'sample_count': summary[9] or 0
            }

    async def get_performance_alerts(self, limit: int = 20) -> List[dict]:
        """获取性能告警"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                SELECT * FROM performance_alerts
                WHERE resolved_at IS NULL
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))

            return [self._row_to_dict(row) for row in cursor.fetchall()]

    async def create_alert(
        self,
        alert_type: str,
        severity: str,
        message: str,
        metric_value: float = None,
        threshold_value: float = None
    ):
        """创建性能告警"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                INSERT INTO performance_alerts
                (alert_type, severity, message, metric_value, threshold_value)
                VALUES (?, ?, ?, ?, ?)
            """, (alert_type, severity, message, metric_value, threshold_value))
            await conn.commit()

    async def clear_performance_alerts(self):
        """清除性能告警"""
        async with self.conn_mgr.get_connection() as conn:
            cursor = await conn.cursor()
            await cursor.execute("""
                UPDATE performance_alerts
                SET resolved_at = ?
                WHERE resolved_at IS NULL
            """, (datetime.now().isoformat(),))
            await conn.commit()

    def _row_to_dict(self, row) -> dict:
        """将数据库行转换为字典"""
        if not row:
            return {}

        columns = [description[0] for description in row.cursor.description]
        return dict(zip(columns, row))
