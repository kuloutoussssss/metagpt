"""
多项目协作API
提供跨项目的协作和资源共享功能
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/collaboration", tags=["collaboration"])


class ShareRequest(BaseModel):
    """分享请求模型"""
    project_id: str
    target_project_ids: List[str]
    share_type: str  # 'knowledge', 'memory', 'all'
    items: Optional[List[int]] = None


class CollaborationRequest(BaseModel):
    """协作请求模型"""
    project_id: str
    collaborator_ids: List[str]
    permissions: List[str]  # ['read', 'write', 'delete']


@router.post("/share")
async def share_resources(
    request: ShareRequest,
    current_user: str = Depends(require_auth)
):
    """分享项目资源到其他项目"""
    try:
        result = db.share_resources(
            project_id=request.project_id,
            target_project_ids=request.target_project_ids,
            share_type=request.share_type,
            items=request.items,
            shared_by=current_user
        )
        logger.info(f"用户 {current_user} 分享资源: {result}")
        return {
            "message": "资源分享成功",
            "shared_count": result
        }
    except Exception as e:
        logger.error(f"分享资源失败: {str(e)}")
        raise HTTPException(status_code=500, detail="分享资源失败")


@router.get("/shared/{project_id}")
async def get_shared_resources(
    project_id: str,
    share_type: Optional[str] = None,
    current_user: str = Depends(require_auth)
):
    """获取项目共享的资源"""
    try:
        resources = await db.get_shared_resources(
            project_id=project_id,
            share_type=share_type
        )
        return {
            "resources": resources,
            "total": len(resources) if resources else 0
        }
    except Exception as e:
        logger.error(f"获取共享资源失败: {str(e)}", exc_info=True)
        return {
            "resources": [],
            "total": 0,
            "error": str(e)
        }


@router.post("/collaborators")
async def add_collaborators(
    request: CollaborationRequest,
    current_user: str = Depends(require_auth)
):
    """添加项目协作者"""
    try:
        result = db.add_collaborators(
            project_id=request.project_id,
            collaborator_ids=request.collaborator_ids,
            permissions=request.permissions,
            added_by=current_user
        )
        logger.info(f"用户 {current_user} 添加协作者: {result}")
        return {
            "message": "协作者添加成功",
            "count": result
        }
    except Exception as e:
        logger.error(f"添加协作者失败: {str(e)}")
        raise HTTPException(status_code=500, detail="添加协作者失败")


@router.get("/collaborators/{project_id}")
async def get_collaborators(
    project_id: str,
    current_user: str = Depends(require_auth)
):
    """获取项目协作者列表"""
    try:
        collaborators = await db.get_collaborators(project_id)
        return {
            "collaborators": collaborators,
            "total": len(collaborators) if collaborators else 0
        }
    except Exception as e:
        logger.error(f"获取协作者失败: {str(e)}", exc_info=True)
        return {
            "collaborators": [],
            "total": 0,
            "error": str(e)
        }


@router.delete("/collaborators/{project_id}/{collaborator_id}")
async def remove_collaborator(
    project_id: str,
    collaborator_id: str,
    current_user: str = Depends(require_auth)
):
    """移除项目协作者"""
    try:
        db.remove_collaborator(project_id, collaborator_id)
        logger.info(f"用户 {current_user} 移除协作者: {collaborator_id}")
        return {"message": "协作者移除成功"}
    except Exception as e:
        logger.error(f"移除协作者失败: {str(e)}")
        raise HTTPException(status_code=500, detail="移除协作者失败")
