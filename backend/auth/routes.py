"""
认证 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import os

from .database import get_db, init_auth_db
from .crud import (
    authenticate_user,
    create_user,
    get_user_by_username,
    update_last_login,
    record_login_attempt,
    is_account_locked,
    create_session,
    get_session,
    delete_session,
    delete_user_sessions,
    get_users,
    update_user,
    delete_user,
    check_user_permission,
    get_session_by_refresh_token,
    refresh_session_tokens
)
from .security import (
    create_access_token,
    create_refresh_token,
    verify_refresh_token,
    get_password_hash,
    verify_password,
    require_auth,
    require_admin,
    get_current_user
)

router = APIRouter(prefix="/api/auth", tags=["认证"])


# ========== Pydantic 模型 ==========

class UserLogin(BaseModel):
    """用户登录请求"""
    username: str
    password: str


class UserCreate(BaseModel):
    """创建用户请求"""
    username: str
    password: str
    email: Optional[str] = None


class UserUpdate(BaseModel):
    """更新用户请求"""
    username: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None


class ChangePassword(BaseModel):
    """修改密码请求"""
    old_password: str
    new_password: str


class Token(BaseModel):
    """令牌响应"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    username: str
    email: Optional[str] = None
    is_active: bool
    is_admin: bool
    created_at: str
    last_login_at: Optional[str] = None


# ========== API 端点 ==========

@router.post("/login", response_model=Token)
async def login(
    user_login: UserLogin,
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    用户登录

    - **username**: 用户名
    - **password**: 密码

    安全特性：
    - Token 通过 HttpOnly Cookie 传递
    - 支持自动从 Cookie 读取
    - WebSocket 连接自动使用 Cookie 认证
    """
    # 获取客户端 IP
    client_ip = request.client.host if request else None

    # 检查账户是否被锁定
    if is_account_locked(db, user_login.username, client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="账户已被锁定，请15分钟后再试"
        )

    # 验证用户
    user = authenticate_user(db, user_login.username, user_login.password)

    if not user:
        # 记录失败尝试
        record_login_attempt(db, user_login.username, client_ip, success=False, user_id=None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 更新最后登录时间
    update_last_login(db, user.id)

    # 记录成功登录
    record_login_attempt(db, user_login.username, client_ip, success=True, user_id=user.id)

    # 创建访问令牌和刷新令牌
    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_refresh_token(data={"sub": user.username})

    # 创建会话
    from logger_config import logger
    logger.info(f"[DEBUG] Creating session for user {user.username}, token: {access_token[:50]}...")
    session = create_session(
        db=db,
        user_id=user.id,
        token=access_token,
        refresh_token=refresh_token,
        expires_in_minutes=60,
        refresh_expires_in_days=7,
        ip_address=client_ip,
        user_agent=request.headers.get("user-agent")
    )
    logger.info(f"[DEBUG] Session created with ID: {session.id}, expires at: {session.expires_at}")

    # 设置 HttpOnly Cookie（安全特性）
    # max_age: 60分钟 * 60秒
    # httponly: 防止 JavaScript 访问 Cookie（防止 XSS 攻击）
    # secure: 仅通过 HTTPS 传输（生产环境）
    # samesite: CSRF 保护
    is_production = os.getenv("ENV") == "production"
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=3600,  # 60分钟
        httponly=True,  # 防止 JS 访问
        secure=is_production,  # 生产环境必须 HTTPS
        samesite="lax",  # CSRF 保护
        path="/"
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=604800,  # 7天
        httponly=True,
        secure=is_production,
        samesite="lax",
        path="/"
    )

    logger.info(f"[SECURITY] Cookie set for user {user.username}, secure={is_production}")

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    current_user: str = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """
    用户登出

    需要认证
    - 删除服务器端会话
    - 清除客户端 Cookie
    """
    # 获取令牌
    authorization = request.headers.get("authorization")
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
        delete_session(db, token)

    # 清除 Cookie
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=os.getenv("ENV") == "production",
        samesite="lax"
    )
    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        secure=os.getenv("ENV") == "production",
        samesite="lax"
    )

    return {"message": "登出成功"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: str = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """
    获取当前用户信息

    需要认证
    """
    user = get_user_by_username(db, current_user)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at.isoformat(),
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    刷新访问令牌

    使用刷新令牌获取新的访问令牌
    """
    # 从请求中获取刷新令牌
    refresh_token_from_cookie = request.cookies.get("refresh_token")
    if not refresh_token_from_cookie:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供刷新令牌"
        )

    # 验证刷新令牌
    payload = verify_refresh_token(refresh_token_from_cookie)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )

    username = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )

    # 验证用户存在
    user = get_user_by_username(db, username)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用"
        )

    # 验证会话
    session = get_session_by_refresh_token(db, refresh_token_from_cookie)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="会话已过期，请重新登录"
        )

    # 生成新的访问令牌和刷新令牌
    new_access_token = create_access_token(data={"sub": username})
    new_refresh_token = create_refresh_token(data={"sub": username})

    # 更新会话
    refresh_session_tokens(
        db=db,
        refresh_token=refresh_token_from_cookie,
        new_access_token=new_access_token,
        new_refresh_token=new_refresh_token
    )

    # 设置新的 Cookie
    is_production = os.getenv("ENV") == "production"
    response.set_cookie(
        key="access_token",
        value=new_access_token,
        max_age=3600,  # 60分钟
        httponly=True,
        secure=is_production,
        samesite="lax",
        path="/"
    )
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        max_age=604800,  # 7天
        httponly=True,
        secure=is_production,
        samesite="lax",
        path="/"
    )

    return {"access_token": new_access_token, "refresh_token": new_refresh_token, "token_type": "bearer"}


@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    request: Request,
    response: Response,
    current_user: str = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """
    修改密码

    需要认证

    - **old_password**: 旧密码
    - **new_password**: 新密码
    """
    user = get_user_by_username(db, current_user)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 验证旧密码
    if not verify_password(password_data.old_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误"
        )

    # 更新密码
    user.hashed_password = get_password_hash(password_data.new_password)
    db.commit()

    # 删除所有会话（强制重新登录）
    delete_user_sessions(db, user.id)

    # 清除 Cookie
    is_production = os.getenv("ENV") == "production"
    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=is_production,
        samesite="lax"
    )
    response.delete_cookie(
        key="refresh_token",
        path="/",
        httponly=True,
        secure=is_production,
        samesite="lax"
    )

    return {"message": "密码修改成功，请重新登录"}


# ========== 管理员端点 ==========

@router.get("/users", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: str = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    获取用户列表

    需要管理员权限
    """
    users = get_users(db, skip=skip, limit=limit)
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            is_admin=user.is_admin,
            created_at=user.created_at.isoformat(),
            last_login_at=user.last_login_at.isoformat() if user.last_login_at else None
        )
        for user in users
    ]


@router.post("/users", response_model=UserResponse)
async def create_new_user(
    user_data: UserCreate,
    current_user: str = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    创建新用户

    需要管理员权限
    """
    # 检查用户名是否已存在
    if get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 检查邮箱是否已存在
    if user_data.email:
        from .crud import get_user_by_email
        if get_user_by_email(db, user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被使用"
            )

    # 创建用户
    user = create_user(
        db=db,
        username=user_data.username,
        password=user_data.password,
        email=user_data.email
    )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at.isoformat(),
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None
    )


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user_info(
    user_id: int,
    user_data: UserUpdate,
    current_user: str = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    更新用户信息

    需要管理员权限
    """
    user = update_user(
        db=db,
        user_id=user_id,
        username=user_data.username,
        email=user_data.email,
        is_active=user_data.is_active,
        is_admin=user_data.is_admin
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at.isoformat(),
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None
    )


@router.delete("/users/{user_id}")
async def delete_user_account(
    user_id: int,
    current_user: str = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    删除用户

    需要管理员权限
    """
    success = delete_user(db, user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return {"message": "用户删除成功"}
