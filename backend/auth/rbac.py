"""
RBAC 权限控制系统
基于角色的访问控制
"""

import logging
from typing import Dict, List, Set, Optional
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class Role(Enum):
    """角色枚举"""

    # 管理角色
    SUPER_ADMIN = "super_admin"      # 超级管理员（拥有所有权限）
    ADMIN = "admin"                  # 管理员

    # 开发角色
    DEVELOPER = "developer"          # 开发者
    ARCHITECT = "architect"          # 架构师

    # 业务角色
    PROJECT_MANAGER = "project_manager"  # 项目经理
    PRODUCT_MANAGER = "product_manager"  # 产品经理

    # 查看角色
    VIEWER = "viewer"                # 只读用户
    GUEST = "guest"                  # 访客


class Permission(Enum):
    """权限枚举"""

    # 项目权限
    PROJECT_CREATE = "project:create"
    PROJECT_READ = "project:read"
    PROJECT_UPDATE = "project:update"
    PROJECT_DELETE = "project:delete"
    PROJECT_RETRY = "project:retry"
    PROJECT_EXPORT = "project:export"

    # Agent权限
    AGENT_READ = "agent:read"
    AGENT_CONFIGURE = "agent:configure"

    # 任务权限
    TASK_READ = "task:read"
    TASK_CREATE = "task:create"
    TASK_UPDATE = "task:update"
    TASK_DELETE = "task:delete"

    # 用户权限
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_MANAGE_ROLES = "user:manage_roles"

    # 系统权限
    SYSTEM_CONFIGURE = "system:configure"
    SYSTEM_MONITOR = "system:monitor"
    SYSTEM_LOGS = "system:logs"

    # 配置权限
    CONFIG_READ = "config:read"
    CONFIG_UPDATE = "config:update"

    # 文件权限
    FILE_READ = "file:read"
    FILE_WRITE = "file:write"
    FILE_DELETE = "file:delete"

    # 会议权限
    MEETING_READ = "meeting:read"
    MEETING_CREATE = "meeting:create"
    MEETING_MANAGE = "meeting:manage"


# 角色权限映射
ROLE_PERMISSIONS: Dict[Role, Set[Permission]] = {
    # 超级管理员：所有权限
    Role.SUPER_ADMIN: {perm for perm in Permission},

    # 管理员：大部分权限（除了角色管理）
    Role.ADMIN: {
        # 项目权限
        Permission.PROJECT_CREATE,
        Permission.PROJECT_READ,
        Permission.PROJECT_UPDATE,
        Permission.PROJECT_DELETE,
        Permission.PROJECT_RETRY,
        Permission.PROJECT_EXPORT,

        # Agent权限
        Permission.AGENT_READ,
        Permission.AGENT_CONFIGURE,

        # 任务权限
        Permission.TASK_READ,
        Permission.TASK_CREATE,
        Permission.TASK_UPDATE,
        Permission.TASK_DELETE,

        # 用户权限
        Permission.USER_READ,
        Permission.USER_CREATE,
        Permission.USER_UPDATE,
        Permission.USER_DELETE,

        # 系统权限
        Permission.SYSTEM_CONFIGURE,
        Permission.SYSTEM_MONITOR,
        Permission.SYSTEM_LOGS,

        # 配置权限
        Permission.CONFIG_READ,
        Permission.CONFIG_UPDATE,

        # 文件权限
        Permission.FILE_READ,
        Permission.FILE_WRITE,
        Permission.FILE_DELETE,

        # 会议权限
        Permission.MEETING_READ,
        Permission.MEETING_CREATE,
        Permission.MEETING_MANAGE,
    },

    # 开发者
    Role.DEVELOPER: {
        # 项目权限
        Permission.PROJECT_READ,
        Permission.PROJECT_CREATE,
        Permission.PROJECT_UPDATE,
        Permission.PROJECT_RETRY,

        # Agent权限
        Permission.AGENT_READ,

        # 任务权限
        Permission.TASK_READ,
        Permission.TASK_CREATE,
        Permission.TASK_UPDATE,

        # 文件权限
        Permission.FILE_READ,
        Permission.FILE_WRITE,

        # 会议权限
        Permission.MEETING_READ,
        Permission.MEETING_CREATE,
    },

    # 架构师
    Role.ARCHITECT: {
        # 项目权限
        Permission.PROJECT_READ,
        Permission.PROJECT_CREATE,
        Permission.PROJECT_UPDATE,

        # Agent权限
        Permission.AGENT_READ,
        Permission.AGENT_CONFIGURE,

        # 任务权限
        Permission.TASK_READ,

        # 文件权限
        Permission.FILE_READ,

        # 会议权限
        Permission.MEETING_READ,
        Permission.MEETING_MANAGE,

        # 系统监控
        Permission.SYSTEM_MONITOR,
    },

    # 项目经理
    Role.PROJECT_MANAGER: {
        # 项目权限
        Permission.PROJECT_READ,
        Permission.PROJECT_CREATE,
        Permission.PROJECT_UPDATE,
        Permission.PROJECT_EXPORT,

        # Agent权限
        Permission.AGENT_READ,

        # 任务权限
        Permission.TASK_READ,
        Permission.TASK_UPDATE,

        # 文件权限
        Permission.FILE_READ,
        Permission.FILE_WRITE,

        # 会议权限
        Permission.MEETING_READ,
        Permission.MEETING_CREATE,
        Permission.MEETING_MANAGE,
    },

    # 产品经理
    Role.PRODUCT_MANAGER: {
        # 项目权限
        Permission.PROJECT_READ,
        Permission.PROJECT_CREATE,
        Permission.PROJECT_UPDATE,

        # Agent权限
        Permission.AGENT_READ,

        # 任务权限
        Permission.TASK_READ,

        # 文件权限
        Permission.FILE_READ,

        # 会议权限
        Permission.MEETING_READ,
        Permission.MEETING_CREATE,
    },

    # 查看者
    Role.VIEWER: {
        # 项目权限
        Permission.PROJECT_READ,

        # Agent权限
        Permission.AGENT_READ,

        # 任务权限
        Permission.TASK_READ,

        # 文件权限
        Permission.FILE_READ,

        # 会议权限
        Permission.MEETING_READ,
    },

    # 访客
    Role.GUEST: {
        # 最小权限
        Permission.PROJECT_READ,
    },
}


@dataclass
class User:
    """用户信息"""

    user_id: str
    username: str
    roles: List[Role]
    permissions: Optional[Set[Permission]] = None

    def __post_init__(self):
        """初始化后处理"""
        if self.permissions is None:
            self.permissions = self._calculate_permissions()

    def _calculate_permissions(self) -> Set[Permission]:
        """计算用户的所有权限"""
        permissions = set()
        for role in self.roles:
            if role in ROLE_PERMISSIONS:
                permissions.update(ROLE_PERMISSIONS[role])
        return permissions

    def has_permission(self, permission: Permission) -> bool:
        """检查用户是否有指定权限"""
        return permission in self.permissions

    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """检查用户是否有任一权限"""
        return any(perm in self.permissions for perm in permissions)

    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """检查用户是否有所有权限"""
        return all(perm in self.permissions for perm in permissions)

    def has_role(self, role: Role) -> bool:
        """检查用户是否有指定角色"""
        return role in self.roles

    def add_role(self, role: Role):
        """添加角色"""
        if role not in self.roles:
            self.roles.append(role)
            self.permissions = self._calculate_permissions()

    def remove_role(self, role: Role):
        """移除角色"""
        if role in self.roles:
            self.roles.remove(role)
            self.permissions = self._calculate_permissions()


class RBACManager:
    """RBAC 管理器"""

    def __init__(self):
        self.users: Dict[str, User] = {}

    def register_user(self, user: User):
        """注册用户"""
        self.users[user.user_id] = user
        logger.info(f"[RBAC] 注册用户: {user.username} ({user.roles})")

    def unregister_user(self, user_id: str):
        """注销用户"""
        if user_id in self.users:
            del self.users[user_id]
            logger.info(f"[RBAC] 注销用户: {user_id}")

    def get_user(self, user_id: str) -> Optional[User]:
        """获取用户"""
        return self.users.get(user_id)

    def check_permission(
        self,
        user_id: str,
        permission: Permission
    ) -> bool:
        """检查用户权限"""
        user = self.get_user(user_id)
        if not user:
            return False
        return user.has_permission(permission)

    def check_role(self, user_id: str, role: Role) -> bool:
        """检查用户角色"""
        user = self.get_user(user_id)
        if not user:
            return False
        return user.has_role(role)

    def grant_permission(
        self,
        user_id: str,
        permission: Permission
    ) -> bool:
        """授予用户权限（直接添加）"""
        user = self.get_user(user_id)
        if not user:
            return False
        user.permissions.add(permission)
        logger.info(f"[RBAC] 授予权限: {user_id} -> {permission.value}")
        return True

    def revoke_permission(
        self,
        user_id: str,
        permission: Permission
    ) -> bool:
        """撤销用户权限"""
        user = self.get_user(user_id)
        if not user:
            return False
        if permission in user.permissions:
            user.permissions.remove(permission)
            logger.info(f"[RBAC] 撤销权限: {user_id} -> {permission.value}")
            return True
        return False

    def add_user_role(self, user_id: str, role: Role) -> bool:
        """为用户添加角色"""
        user = self.get_user(user_id)
        if not user:
            return False
        user.add_role(role)
        logger.info(f"[RBAC] 添加角色: {user_id} -> {role.value}")
        return True

    def remove_user_role(self, user_id: str, role: Role) -> bool:
        """移除用户角色"""
        user = self.get_user(user_id)
        if not user:
            return False
        user.remove_role(role)
        logger.info(f"[RBAC] 移除角色: {user_id} -> {role.value}")
        return True

    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """获取用户所有权限"""
        user = self.get_user(user_id)
        if not user:
            return set()
        return user.permissions

    def get_user_roles(self, user_id: str) -> List[Role]:
        """获取用户所有角色"""
        user = self.get_user(user_id)
        if not user:
            return []
        return user.roles


# 全局 RBAC 管理器
_global_rbac: Optional[RBACManager] = None


def get_rbac_manager() -> RBACManager:
    """获取全局 RBAC 管理器单例"""
    global _global_rbac
    if _global_rbac is None:
        _global_rbac = RBACManager()
    return _global_rbac


def init_rbac_manager() -> RBACManager:
    """初始化全局 RBAC 管理器"""
    global _global_rbac
    if _global_rbac is None:
        _global_rbac = RBACManager()
    return _global_rbac


# 权限检查装饰器
def require_permission(permission: Permission):
    """权限检查装饰器"""

    def decorator(func):
        async def wrapper(*args, **kwargs):
            # 从kwargs中获取user_id
            user_id = kwargs.get('user_id')

            if not user_id:
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="未授权访问"
                )

            rbac = get_rbac_manager()
            if not rbac.check_permission(user_id, permission):
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"需要权限: {permission.value}"
                )

            return await func(*args, **kwargs)

        return wrapper

    return decorator


# 角色检查装饰器
def require_role(role: Role):
    """角色检查装饰器"""

    def decorator(func):
        async def wrapper(*args, **kwargs):
            # 从kwargs中获取user_id
            user_id = kwargs.get('user_id')

            if not user_id:
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="未授权访问"
                )

            rbac = get_rbac_manager()
            if not rbac.check_role(user_id, role):
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"需要角色: {role.value}"
                )

            return await func(*args, **kwargs)

        return wrapper

    return decorator
