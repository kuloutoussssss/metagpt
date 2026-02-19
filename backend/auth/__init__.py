"""
认证模块
提供用户认证、授权和会话管理功能
"""
from .database import init_auth_db, get_db
from .models import User, Role, Permission, UserRole, RolePermission, LoginAttempt, Session
from .security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    get_current_user,
    require_auth,
    require_admin
)
from .routes import router as auth_router

__all__ = [
    'init_auth_db',
    'get_db',
    'User',
    'Role',
    'Permission',
    'UserRole',
    'RolePermission',
    'LoginAttempt',
    'Session',
    'verify_password',
    'get_password_hash',
    'create_access_token',
    'decode_access_token',
    'get_current_user',
    'require_auth',
    'require_admin',
    'auth_router'
]
