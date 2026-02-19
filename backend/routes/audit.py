"""审计日志路由"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from database.database import db
from logger_config import logger

router = APIRouter()


@router.get("/logs")
async def get_audit_logs(
    user_id: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """获取审计日志"""
    try:
        logs = await db.get_audit_logs(user_id, action, resource_type, limit, offset)
        return {
            "logs": logs,
            "total": len(logs),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"获取审计日志失败: {e}")
        raise HTTPException(status_code=500, detail="获取审计日志失败")


@router.get("/statistics")
async def get_audit_statistics(days: int = 30):
    """获取审计统计信息"""
    try:
        stats = await db.get_audit_statistics(days)
        return stats
    except Exception as e:
        logger.error(f"获取审计统计失败: {e}")
        raise HTTPException(status_code=500, detail="获取审计统计失败")
