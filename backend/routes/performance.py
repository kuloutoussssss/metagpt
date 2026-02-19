"""
性能监控API
提供系统性能指标和监控数据
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging
from datetime import datetime, timedelta

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/performance", tags=["performance"])


class PerformanceMetrics(BaseModel):
    """性能指标模型"""
    timestamp: datetime
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    api_response_time: float
    active_connections: int
    error_rate: float


@router.get("/metrics")
async def get_performance_metrics(
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    current_user: str = Depends(require_auth)
):
    """获取性能指标"""
    try:
        if not end_time:
            end_time = datetime.now()
        if not start_time:
            start_time = end_time - timedelta(hours=24)

        metrics = db.get_performance_metrics(start_time, end_time)
        return {
            "metrics": metrics,
            "total": len(metrics)
        }
    except Exception as e:
        logger.error(f"获取性能指标失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取性能指标失败")


@router.get("/summary")
async def get_performance_summary(
    current_user: str = Depends(require_auth)
):
    """获取性能摘要"""
    try:
        summary = db.get_performance_summary()
        return summary
    except Exception as e:
        logger.error(f"获取性能摘要失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取性能摘要失败")


@router.get("/alerts")
async def get_performance_alerts(
    limit: int = 20,
    current_user: str = Depends(require_auth)
):
    """获取性能告警"""
    try:
        alerts = db.get_performance_alerts(limit)
        return {
            "alerts": alerts,
            "total": len(alerts)
        }
    except Exception as e:
        logger.error(f"获取性能告警失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取性能告警失败")


@router.delete("/alerts")
async def clear_performance_alerts(
    current_user: str = Depends(require_auth)
):
    """清除性能告警"""
    try:
        db.clear_performance_alerts()
        return {"message": "性能告警已清除"}
    except Exception as e:
        logger.error(f"清除性能告警失败: {str(e)}")
        raise HTTPException(status_code=500, detail="清除性能告警失败")
