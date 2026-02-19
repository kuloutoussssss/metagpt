"""
安全模块
包含密码哈希、JWT 令牌处理等安全相关功能
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import os
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import get_db

# 密码哈希上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT 配置
def get_secret_key() -> str:
    """获取 JWT 密钥"""
    secret_key = os.getenv("JWT_SECRET_KEY")
    if not secret_key or secret_key == "your-secret-key-change-this-in-production":
        # 生成随机的安全密钥
        import secrets
        return secrets.token_urlsafe(32)
    return secret_key

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 令牌有效期 60 分钟
REFRESH_TOKEN_EXPIRE_DAYS = 7  # 刷新令牌有效期 7 天

# HTTP Bearer 认证（设置 auto_error=False 以手动处理错误）
security = HTTPBearer(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return pwd_context.hash(password)


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """创建访问令牌"""
    to_encode = data.copy()

    # 使用带时区的UTC时间
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # JWT的exp字段使用时间戳(秒)
    to_encode.update({"exp": int(expire.timestamp())})
    encoded_jwt = jwt.encode(to_encode, get_secret_key(), algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """解码访问令牌"""
    try:
        payload = jwt.decode(token, get_secret_key(), algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def create_refresh_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """创建刷新令牌"""
    to_encode = data.copy()

    # 使用带时区的UTC时间
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    # JWT的exp字段使用时间戳(秒)
    to_encode.update({"exp": int(expire.timestamp()), "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, get_secret_key(), algorithm=ALGORITHM)
    return encoded_jwt


def verify_refresh_token(token: str) -> Optional[Dict[str, Any]]:
    """验证刷新令牌"""
    try:
        payload = jwt.decode(token, get_secret_key(), algorithms=[ALGORITHM])
        # 检查是否是刷新令牌
        if payload.get("type") != "refresh":
            return None
        return payload
    except JWTError:
        return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[str]:
    """
    获取当前用户

    用法:
        @app.get("/api/protected")
        async def protected_route(current_user: str = Depends(get_current_user)):
            return {"message": f"Hello, {current_user}"}
    """
    # 添加调试日志
    from logger_config import logger
    logger.info(f"[DEBUG] get_current_user called, credentials: {credentials}")
    
    if credentials is None:
        logger.error("[DEBUG] No credentials provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 验证会话是否存在且未过期
    from .crud import get_session
    logger.info(f"[DEBUG] Checking session for token: {token[:50]}...")
    session = get_session(db, token)
    logger.info(f"[DEBUG] Session found: {session is not None}")
    if not session:
        logger.error(f"[DEBUG] Session not found for token: {token[:50]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="会话已过期或无效，请重新登录",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return username


def require_auth(current_user: str = Depends(get_current_user)) -> str:
    """
    要求用户认证

    用法:
        @app.get("/api/protected")
        async def protected_route(current_user: str = Depends(require_auth)):
            return {"message": f"Hello, {current_user}"}
    """
    return current_user



def require_admin(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> str:
    """
    要求管理员权限

    用法:
        @app.get("/api/admin")
        async def admin_route(current_user: str = Depends(require_admin)):
            return {"message": f"Hello, Admin {current_user}"}
    """
    # 从数据库检查用户是否是管理员（避免循环导入）
    from .models import User
    user = db.query(User).filter(User.username == current_user).first()
    if not user or not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user
