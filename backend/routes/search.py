"""
高级搜索API
提供跨项目的全局搜索功能
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchRequest(BaseModel):
    """搜索请求模型"""
    keyword: str
    search_type: Optional[str] = "all"  # all, knowledge, memory, project, task, log
    project_id: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    limit: int = 20


@router.post("/")
async def search(
    request: SearchRequest,
    current_user: str = Depends(require_auth)
):
    """执行全局搜索"""
    try:
        results = await db.advanced_search(
            keyword=request.keyword,
            search_type=request.search_type,
            project_id=request.project_id,
            filters=request.filters,
            limit=request.limit
        )

        # 保存搜索历史
        await db.save_search_history(
            user_id=current_user,
            keyword=request.keyword,
            search_type=request.search_type,
            result_count=len(results)
        )

        return {
            "results": results,
            "total": len(results)
        }
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise HTTPException(status_code=500, detail="搜索失败")


@router.get("/suggestions")
async def get_search_suggestions(
    keyword: str,
    limit: int = 10,
    current_user: str = Depends(require_auth)
):
    """获取搜索建议"""
    try:
        suggestions = await db.get_search_suggestions(keyword, limit)
        return {
            "suggestions": suggestions
        }
    except Exception as e:
        logger.error(f"获取搜索建议失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取搜索建议失败")


@router.get("/history")
async def get_search_history(
    limit: int = 20,
    current_user: str = Depends(require_auth)
):
    """获取搜索历史"""
    try:
        history = await db.get_search_history(current_user, limit)
        return {
            "history": history
        }
    except Exception as e:
        logger.error(f"获取搜索历史失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取搜索历史失败")


@router.delete("/history")
async def clear_search_history(
    current_user: str = Depends(require_auth)
):
    """清除搜索历史"""
    try:
        await db.clear_search_history(current_user)
        return {"message": "搜索历史已清除"}
    except Exception as e:
        logger.error(f"清除搜索历史失败: {str(e)}")
        raise HTTPException(status_code=500, detail="清除搜索历史失败")
