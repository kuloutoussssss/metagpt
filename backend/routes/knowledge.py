"""
知识库管理API
提供项目级别的知识库管理功能
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


class KnowledgeItem(BaseModel):
    """知识项模型"""
    id: Optional[int] = None
    project_id: str
    title: str
    content: str
    category: str
    tags: List[str] = []
    version: int = 1
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class KnowledgeSearchRequest(BaseModel):
    """知识搜索请求"""
    project_id: str
    keyword: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    limit: int = 20


@router.post("/items")
async def create_knowledge_item(
    item: KnowledgeItem,
    current_user: str = Depends(require_auth)
):
    """创建知识项"""
    try:
        # 如果前端没有提供 created_by，使用当前登录用户
        created_by = item.created_by if item.created_by is not None else current_user
        result = await db.create_knowledge_item(
            project_id=item.project_id,
            title=item.title,
            content=item.content,
            category=item.category,
            tags=item.tags,
            created_by=created_by
        )
        logger.info(f"用户 {current_user} 创建知识项: {item.title}")
        return {"message": "知识项创建成功", "id": result}
    except Exception as e:
        logger.error(f"创建知识项失败: {str(e)}")
        raise HTTPException(status_code=500, detail="创建知识项失败")


@router.get("/items/{item_id}")
async def get_knowledge_item(
    item_id: int,
    current_user: str = Depends(require_auth)
):
    """获取知识项详情"""
    try:
        item = await db.get_knowledge_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="知识项不存在")
        return item
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取知识项失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取知识项失败")


@router.post("/items/search")
async def search_knowledge(
    request: KnowledgeSearchRequest,
    current_user: str = Depends(require_auth)
):
    """搜索知识"""
    try:
        results = await db.search_knowledge(
            project_id=request.project_id,
            keyword=request.keyword,
            category=request.category,
            tags=request.tags,
            limit=request.limit
        )
        return {
            "results": results,
            "total": len(results)
        }
    except Exception as e:
        logger.error(f"搜索知识失败: {str(e)}")
        raise HTTPException(status_code=500, detail="搜索知识失败")


@router.put("/items/{item_id}")
async def update_knowledge_item(
    item_id: int,
    item: KnowledgeItem,
    current_user: str = Depends(require_auth)
):
    """更新知识项"""
    try:
        await db.update_knowledge_item(
            item_id=item_id,
            title=item.title,
            content=item.content,
            category=item.category,
            tags=item.tags,
            updated_by=current_user
        )
        logger.info(f"用户 {current_user} 更新知识项: {item_id}")
        return {"message": "知识项更新成功"}
    except Exception as e:
        logger.error(f"更新知识项失败: {str(e)}")
        raise HTTPException(status_code=500, detail="更新知识项失败")


@router.delete("/items/{item_id}")
async def delete_knowledge_item(
    item_id: int,
    current_user: str = Depends(require_auth)
):
    """删除知识项"""
    try:
        await db.delete_knowledge_item(item_id)
        logger.info(f"用户 {current_user} 删除知识项: {item_id}")
        return {"message": "知识项删除成功"}
    except Exception as e:
        logger.error(f"删除知识项失败: {str(e)}")
        raise HTTPException(status_code=500, detail="删除知识项失败")


@router.get("/categories")
async def get_categories(
    project_id: str,
    current_user: str = Depends(require_auth)
):
    """获取知识分类列表"""
    try:
        categories = await db.get_knowledge_categories(project_id)
        return {"categories": categories}
    except Exception as e:
        logger.error(f"获取知识分类失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取知识分类失败")


@router.get("/history/{item_id}")
async def get_knowledge_history(
    item_id: int,
    current_user: str = Depends(require_auth)
):
    """获取知识项的版本历史"""
    try:
        history = await db.get_knowledge_history(item_id)
        return {"history": history}
    except Exception as e:
        logger.error(f"获取知识历史失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取知识历史失败")
