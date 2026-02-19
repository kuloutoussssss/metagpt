"""缓存管理路由"""
import logging
from fastapi import APIRouter, HTTPException
from cache import get_cache_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/status")
async def get_cache_status():
    """获取缓存状态"""
    try:
        cache_manager = get_cache_manager()
        
        # 判断使用的是 Redis 还是内存缓存
        if hasattr(cache_manager, '_use_memory_cache'):
            cache_type = "memory" if cache_manager._use_memory_cache else "redis"
            status = "connected" if cache_type == "redis" or not cache_manager._use_memory_cache else "fallback"
        elif hasattr(cache_manager, '_redis_client'):
            cache_type = "redis"
            status = "connected"
        else:
            cache_type = "memory"
            status = "connected"
        
        return {
            "cache_type": cache_type,
            "status": status,
            "message": f"使用 {cache_type} 缓存"
        }
    except Exception as e:
        logger.error(f"获取缓存状态失败: {e}")
        return {
            "cache_type": "unknown",
            "status": "error",
            "message": f"获取缓存状态失败: {str(e)}"
        }


@router.get("/statistics")
async def get_cache_statistics():
    """获取缓存统计信息"""
    try:
        cache_manager = get_cache_manager()
        stats = cache_manager.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"获取缓存统计失败: {e}")
        raise HTTPException(status_code=500, detail="获取缓存统计失败")


@router.delete("/")
async def clear_cache():
    """清空缓存"""
    try:
        cache_manager = get_cache_manager()
        cache_manager.clear()
        return {"message": "缓存已清空"}
    except Exception as e:
        logger.error(f"清空缓存失败: {e}")
        raise HTTPException(status_code=500, detail="清空缓存失败")


@router.get("/list")
async def get_cache_list():
    """获取缓存列表"""
    try:
        cache_manager = get_cache_manager()
        cache_list = []
        
        # 遍历所有缓存元数据
        for cache_key, metadata in cache_manager._cache_metadata.items():
            cache_list.append({
                "cache_key": cache_key,
                "type": metadata.get("type", "unknown"),
                "created_at": metadata.get("created_at"),
                "expires_at": metadata.get("expires_at"),
                "project_id": metadata.get("project_id"),
                "agent": metadata.get("agent"),
                "file": metadata.get("file")
            })
        
        # 按创建时间排序
        cache_list.sort(key=lambda x: x["created_at"], reverse=True)
        
        return {
            "cache_list": cache_list,
            "total": len(cache_list)
        }
    except Exception as e:
        logger.error(f"获取缓存列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取缓存列表失败")



@router.delete("/{cache_key}")
async def delete_cache_item(cache_key: str):
    """删除单个缓存项"""
    try:
        cache_manager = get_cache_manager()
        cache_manager.delete(cache_key)
        return {"message": f"缓存项 {cache_key} 已删除"}
    except Exception as e:
        logger.error(f"删除缓存项失败: {e}")
        raise HTTPException(status_code=500, detail="删除缓存项失败")


@router.get("/similar")
async def get_similar_requirements(requirement: str, threshold: float = 0.85):
    """查找相似需求"""
    try:
        cache_manager = get_cache_manager()
        similar = cache_manager.get_similar_requirements(requirement, threshold)
        return {
            "similar_requirements": similar,
            "total": len(similar)
        }
    except Exception as e:
        logger.error(f"查找相似需求失败: {e}")
        raise HTTPException(status_code=500, detail="查找相似需求失败")
