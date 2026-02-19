"""任务管理路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List
import asyncio
from auth import require_auth
from database.database import db
from logger_config import logger
from retry_manager import resume_project_execution

router = APIRouter()

# 全局变量
projects = {}
manager = None
DEFAULT_OUTPUT_DIR = ""


def set_globals(projects_dict, conn_manager, output_dir):
    """设置全局变量"""
    global projects, manager, DEFAULT_OUTPUT_DIR
    projects = projects_dict
    manager = conn_manager
    DEFAULT_OUTPUT_DIR = output_dir


class RetryRequest(BaseModel):
    task_ids: List[int]
    mode: str = "full"


@router.get("/")
async def list_all_tasks(status: str = None):
    """列出所有任务"""
    query = "SELECT * FROM tasks"
    params = []

    if status:
        query += " WHERE status = ?"
        params.append(status)

    query += " ORDER BY created_at DESC"

    async with db.conn_mgr.get_connection() as conn:
        cursor = await conn.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


@router.get("/statistics")
async def get_tasks_statistics():
    """获取任务统计信息"""
    return db.get_statistics()


@router.delete("/{task_id}")
async def delete_task(task_id: int, current_user: str = Depends(require_auth)):
    """删除单个任务"""
    logger.info(f"用户 {current_user} 删除任务: {task_id}")
    success = db.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"message": "任务删除成功"}


@router.delete("/")
async def delete_tasks(task_ids: List[int], current_user: str = Depends(require_auth)):
    """批量删除任务"""
    logger.info(f"用户 {current_user} 批量删除任务: {task_ids}")
    count = db.delete_tasks(task_ids)
    return {"message": f"成功删除 {count} 个任务", "count": count}


@router.post("/{task_id}/retry")
async def retry_task(task_id: int, mode: str = "full"):
    """重试单个任务"""
    success = db.reset_task_by_mode(task_id, mode)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 获取项目ID并更新项目状态
    async with db.conn_mgr.get_connection() as conn:
        cursor = await conn.execute("SELECT project_id FROM tasks WHERE id = ?", (task_id,))
        row = await cursor.fetchone()
        if row:
            project_id = row["project_id"]
            await db.update_project_status(project_id, "processing")

    mode_text = {
        "full": "完全重置",
        "continue": "继续执行",
        "smart": "智能重试"
    }
    return {"message": f"任务已{mode_text.get(mode, '重置')}", "mode": mode}


@router.post("/retry")
async def retry_tasks(request: RetryRequest, current_user: str = Depends(require_auth)):
    """批量重试任务"""
    logger.info(f"用户 {current_user} 批量重试任务: {request.task_ids}")
    count = await db.reset_tasks_by_mode(request.task_ids, request.mode)

    # 获取项目ID并启动执行
    if request.task_ids:
        placeholders = ','.join(['?' for _ in request.task_ids])
        query = f"SELECT DISTINCT project_id FROM tasks WHERE id IN ({placeholders})"

        async with db.conn_mgr.get_connection() as conn:
            cursor = await conn.execute(query, request.task_ids)
            project_ids = []
            async for row in cursor:
                project_ids.append(dict(row)["project_id"])

            # 更新项目状态为 processing
            for project_id in project_ids:
                await db.update_project_status(project_id, "processing")

            for project_id in project_ids:
                asyncio.create_task(resume_project_execution(
                    project_id, projects, db, manager, DEFAULT_OUTPUT_DIR
                ))

    mode_text = {
        "full": "完全重置",
        "continue": "继续执行",
        "smart": "智能重试"
    }

    return {
        "message": f"成功{mode_text.get(request.mode, '重置')} {count} 个任务并启动执行",
        "count": count,
        "mode": request.mode
    }
