"""
智能推荐API
提供基于记忆和知识的智能推荐功能
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
import logging

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


class RecommendationRequest(BaseModel):
    """推荐请求模型"""
    project_id: str
    agent_name: Optional[str] = None
    context: Optional[str] = None
    task_type: Optional[str] = None
    limit: int = 5


@router.post("/knowledge")
async def recommend_knowledge(
    request: RecommendationRequest,
    current_user: str = Depends(require_auth)
):
    """推荐相关知识"""
    try:
        logger.info(f"获取知识推荐: project_id={request.project_id}, agent={request.agent_name}")
        recommendations = await db.recommend_knowledge(
            project_id=request.project_id,
            agent_name=request.agent_name,
            context=request.context,
            task_type=request.task_type,
            limit=request.limit
        )
        logger.info(f"知识推荐成功: 共 {len(recommendations)} 条")
        return {
            "recommendations": recommendations,
            "total": len(recommendations)
        }
    except Exception as e:
        import traceback
        logger.error(f"推荐知识失败: {str(e)}\n{traceback.format_exc()}")
        # 返回空结果而不是抛出错误，避免影响前端
        return {
            "recommendations": [],
            "total": 0,
            "error": str(e)
        }


@router.post("/memories")
async def recommend_memories(
    request: RecommendationRequest,
    current_user: str = Depends(require_auth)
):
    """推荐相关记忆"""
    try:
        logger.info(f"获取记忆推荐: project_id={request.project_id}, agent={request.agent_name}")
        recommendations = await db.recommend_memories(
            project_id=request.project_id,
            agent_name=request.agent_name,
            context=request.context,
            task_type=request.task_type,
            limit=request.limit
        )
        logger.info(f"记忆推荐成功: 共 {len(recommendations)} 条")
        return {
            "recommendations": recommendations,
            "total": len(recommendations)
        }
    except Exception as e:
        import traceback
        logger.error(f"推荐记忆失败: {str(e)}\n{traceback.format_exc()}")
        # 返回空结果而不是抛出错误，避免影响前端
        return {
            "recommendations": [],
            "total": 0,
            "error": str(e)
        }


@router.post("/similar-projects")
async def recommend_similar_projects(
    request: RecommendationRequest,
    current_user: str = Depends(require_auth)
):
    """推荐相似项目"""
    try:
        logger.info(f"获取相似项目推荐: project_id={request.project_id}")
        recommendations = await db.recommend_similar_projects(
            project_id=request.project_id,
            limit=request.limit
        )
        logger.info(f"相似项目推荐成功: 共 {len(recommendations)} 条")
        return {
            "recommendations": recommendations,
            "total": len(recommendations)
        }
    except Exception as e:
        import traceback
        logger.error(f"推荐相似项目失败: {str(e)}\n{traceback.format_exc()}")
        # 返回空结果而不是抛出错误，避免影响前端
        return {
            "recommendations": [],
            "total": 0,
            "error": str(e)
        }
