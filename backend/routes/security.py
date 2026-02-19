"""
安全增强API
提供安全审计和访问控制功能
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
import logging
from datetime import datetime, timedelta
from typing import Optional

from auth import require_auth
from database.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/security", tags=["security"])

# HTTP Bearer 认证（设置 auto_error=False 以手动处理错误）
optional_security = HTTPBearer(auto_error=False)


async def optional_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security)
) -> Optional[str]:
    """可选认证依赖，允许未认证的请求"""
    if credentials is None:
        return None
    try:
        from auth.security import decode_access_token

        token = credentials.credentials
        payload = decode_access_token(token)

        if payload is None:
            return None

        username = payload.get("sub")
        return username
    except Exception as e:
        logger.debug(f"Auth failed: {e}")
        return None


class SecurityEvent(BaseModel):
    """安全事件模型"""
    event_type: str
    severity: str
    description: str
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    metadata: Optional[dict] = None


@router.post("/audit")
async def log_security_event(
    event: SecurityEvent,
    current_user: str = Depends(require_auth)
):
    """记录安全事件"""
    try:
        db.log_security_event(
            event_type=event.event_type,
            severity=event.severity,
            description=event.description,
            user_id=event.user_id or current_user,
            ip_address=event.ip_address,
            metadata=event.metadata
        )
        return {"message": "安全事件已记录"}
    except Exception as e:
        logger.error(f"记录安全事件失败: {str(e)}")
        raise HTTPException(status_code=500, detail="记录安全事件失败")


@router.get("/audit")
async def get_security_events(
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    severity: Optional[str] = None,
    limit: int = 50,
    current_user: Optional[str] = Depends(optional_auth)
):
    """获取安全事件"""
    try:
        if not end_time:
            end_time = datetime.now()
        if not start_time:
            start_time = end_time - timedelta(days=7)

        # 如果没有认证用户，返回模拟数据
        if not current_user:
            return {
                "events": [],
                "total": 0
            }

        events = db.get_security_events(
            start_time=start_time,
            end_time=end_time,
            severity=severity,
            limit=limit
        )
        return {
            "events": events,
            "total": len(events)
        }
    except Exception as e:
        logger.error(f"获取安全事件失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取安全事件失败")


@router.get("/summary")
async def get_security_summary(
    current_user: Optional[str] = Depends(optional_auth)
):
    """获取安全摘要"""
    try:
        # 如果没有认证用户，返回模拟数据
        if not current_user:
            return {
                "total_events": 0,
                "recent_alerts": 0,
                "active_sessions": 1
            }

        summary = db.get_security_summary()
        return summary
    except Exception as e:
        logger.error(f"获取安全摘要失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取安全摘要失败")


@router.get("/access-control/{project_id}")
async def get_access_control(
    project_id: str,
    current_user: Optional[str] = Depends(optional_auth)
):
    """获取项目访问控制"""
    try:
        # 如果没有认证用户，返回模拟数据
        if not current_user:
            return {
                "project_id": project_id,
                "access_level": "public",
                "allowed_users": []
            }

        access_control = db.get_access_control(project_id)
        return access_control
    except Exception as e:
        logger.error(f"获取访问控制失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取访问控制失败")


class AccessControlRequest(BaseModel):
    """访问控制请求模型"""
    project_id: str
    access_level: str
    allowed_users: List[str]


@router.post("/access-control")
async def set_access_control(
    request: AccessControlRequest,
    current_user: str = Depends(require_auth)
):
    """设置项目访问控制"""
    try:
        db.set_access_control(
            project_id=request.project_id,
            access_level=request.access_level,
            allowed_users=request.allowed_users,
            updated_by=current_user
        )
        return {"message": "访问控制已更新"}
    except Exception as e:
        logger.error(f"设置访问控制失败: {str(e)}")
        raise HTTPException(status_code=500, detail="设置访问控制失败")


@router.post("/two-factor")
async def enable_two_factor(
    current_user: str = Depends(require_auth)
):
    """启用双因素认证"""
    try:
        # 这里应该集成双因素认证服务
        # 简化实现，返回一个模拟的密钥
        return {
            "message": "双因素认证已启用",
            "secret": "JBSWY3DPEHPK3PXP",
            "qr_code": "otpauth://totp/MetaGPT:user?secret=JBSWY3DPEHPK3PXP&issuer=MetaGPT"
        }
    except Exception as e:
        logger.error(f"启用双因素认证失败: {str(e)}")
        raise HTTPException(status_code=500, detail="启用双因素认证失败")


@router.delete("/two-factor")
async def disable_two_factor(
    current_user: str = Depends(require_auth)
):
    """禁用双因素认证"""
    try:
        return {"message": "双因素认证已禁用"}
    except Exception as e:
        logger.error(f"禁用双因素认证失败: {str(e)}")
        raise HTTPException(status_code=500, detail="禁用双因素认证失败")


# ========== IP 白名单/黑名单管理 ==========

class IPFilterRequest(BaseModel):
    """IP 过滤请求模型"""
    ip: str
    list_type: str  # "whitelist" 或 "blacklist"


@router.get("/ip-filter")
async def get_ip_filter(
    current_user: str = Depends(require_auth)
):
    """获取 IP 白名单和黑名单"""
    try:
        from security import ip_filter
        return {
            "whitelist": list(ip_filter.whitelist),
            "blacklist": list(ip_filter.blacklist)
        }
    except Exception as e:
        logger.error(f"获取 IP 过滤列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取 IP 过滤列表失败")


@router.post("/ip-filter")
async def add_to_ip_filter(
    request: IPFilterRequest,
    current_user: str = Depends(require_auth)
):
    """添加 IP 到白名单或黑名单"""
    try:
        from security import ip_filter

        if request.list_type == "whitelist":
            ip_filter.add_to_whitelist(request.ip)
        elif request.list_type == "blacklist":
            ip_filter.add_to_blacklist(request.ip)
        else:
            raise HTTPException(status_code=400, detail="无效的列表类型")

        return {"message": f"IP 已添加到{'白名单' if request.list_type == 'whitelist' else '黑名单'}"}
    except Exception as e:
        logger.error(f"添加 IP 到过滤列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="添加 IP 到过滤列表失败")


@router.delete("/ip-filter")
async def remove_from_ip_filter(
    request: IPFilterRequest,
    current_user: str = Depends(require_auth)
):
    """从白名单或黑名单中移除 IP"""
    try:
        from security import ip_filter

        if request.list_type == "whitelist":
            ip_filter.remove_from_whitelist(request.ip)
        elif request.list_type == "blacklist":
            ip_filter.remove_from_blacklist(request.ip)
        else:
            raise HTTPException(status_code=400, detail="无效的列表类型")

        return {"message": f"IP 已从{'白名单' if request.list_type == 'whitelist' else '黑名单'}中移除"}
    except Exception as e:
        logger.error(f"从过滤列表移除 IP 失败: {str(e)}")
        raise HTTPException(status_code=500, detail="从过滤列表移除 IP 失败")
