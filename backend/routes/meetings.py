"""
会议管理路由
提供会议相关的API接口
"""

from fastapi import APIRouter, Depends
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime

from database.database import db
from websocket import get_manager


router = APIRouter()


class MeetingResponse(BaseModel):
    """会议响应模型"""
    meeting_id: str
    project_id: str
    topic: str
    status: str
    participants: List[str]
    decisions: List[Dict]
    summary: str
    created_at: datetime


class StandupBriefingResponse(BaseModel):
    """站会简报响应模型"""
    project_id: str
    briefing: str
    blockers: List[str]
    created_at: datetime


@router.get("/meetings")
async def list_meetings(
    project_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20
):
    """获取会议列表"""
    # 从数据库获取会议记录
    if project_id:
        # 查询特定项目的会议
        # TODO: 实现数据库查询
        pass

    # 返回示例数据
    return {
        "meetings": [],
        "total": 0
    }


@router.get("/meetings/{meeting_id}")
async def get_meeting_detail(meeting_id: str):
    """获取会议详情"""
    # 从数据库获取会议详情
    # TODO: 实现数据库查询
    return {
        "meeting_id": meeting_id,
        "topic": "",
        "status": "",
        "participants": [],
        "decisions": [],
        "summary": ""
    }


@router.get("/projects/{project_id}/standup")
async def get_latest_standup(project_id: str):
    """获取最新的站会简报"""
    # 从日志中查找站会记录
    logs = await db.get_project_logs(project_id, limit=50)

    standup_logs = [log for log in logs if "每日站会简报" in log.get("message", "")]
    blockers = []

    if standup_logs:
        latest_log = standup_logs[0]
        briefing = latest_log.get("message", "")

        # 提取阻塞问题
        if "阻塞问题" in briefing:
            lines = briefing.split("\n")
            in_blockers = False
            for line in lines:
                if "阻塞问题" in line:
                    in_blockers = True
                    continue
                if in_blockers and line.strip():
                    if line.startswith("-") or line.startswith("•"):
                        blockers.append(line.strip().lstrip("-• "))

        return {
            "project_id": project_id,
            "briefing": briefing,
            "blockers": blockers,
            "created_at": latest_log.get("created_at", datetime.now())
        }

    return {
        "project_id": project_id,
        "briefing": "",
        "blockers": [],
        "created_at": datetime.now()
    }


@router.get("/projects/{project_id}/reviews")
async def get_project_reviews(project_id: str):
    """获取项目的评审记录"""
    # 从日志中查找评审记录
    logs = await db.get_project_logs(project_id, limit=50)

    review_logs = [log for log in logs if "评审结果" in log.get("message", "")]
    reviews = []

    for log in review_logs:
        message = log.get("message", "")
        passed = "通过" in message
        reviews.append({
            "review_id": log.get("id", ""),
            "passed": passed,
            "message": message,
            "created_at": log.get("created_at", datetime.now())
        })

    return {
        "project_id": project_id,
        "reviews": reviews,
        "total": len(reviews)
    }


@router.get("/projects/{project_id}/retrospectives")
async def get_project_retrospectives(project_id: str):
    """获取项目的复盘报告"""
    # 从日志中查找复盘记录
    logs = await db.get_project_logs(project_id, limit=50)

    retro_logs = [log for log in logs if "复盘报告" in log.get("message", "")]
    retrospectives = []

    for log in retro_logs:
        message = log.get("message", "")
        retrospectives.append({
            "retrospective_id": log.get("id", ""),
            "message": message,
            "created_at": log.get("created_at", datetime.now())
        })

    return {
        "project_id": project_id,
        "retrospectives": retrospectives,
        "total": len(retrospectives)
    }


@router.post("/projects/{project_id}/trigger-standup")
async def trigger_manual_standup(project_id: str):
    """手动触发站会"""
    # TODO: 实现手动触发站会
    return {
        "success": True,
        "message": "站会已触发"
    }


@router.post("/projects/{project_id}/trigger-review")
async def trigger_manual_review(
    project_id: str,
    review_type: str
):
    """手动触发评审会"""
    # TODO: 实现手动触发评审会
    return {
        "success": True,
        "message": f"{review_type}评审会已触发"
    }


@router.post("/projects/{project_id}/trigger-retrospective")
async def trigger_manual_retrospective(project_id: str):
    """手动触发复盘会"""
    # TODO: 实现手动触发复盘会
    return {
        "success": True,
        "message": "复盘会已触发"
    }
