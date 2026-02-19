"""
用户认证 CRUD 操作
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
import os
from .models import User, Role, Permission, UserRole, RolePermission, LoginAttempt, Session
from .security import get_password_hash, verify_password


# ========== 用户操作 ==========

def get_user(db: Session, user_id: int) -> Optional[User]:
    """根据 ID 获取用户"""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """根据用户名获取用户"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """根据邮箱获取用户"""
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """获取用户列表"""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(
    db: Session,
    username: str,
    password: str,
    email: str = None,
    is_admin: bool = False
) -> User:
    """创建新用户"""
    hashed_password = get_password_hash(password)
    db_user = User(
        username=username,
        hashed_password=hashed_password,
        email=email,
        is_admin=is_admin
    )
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except Exception as e:
        db.rollback()
        raise e

    # 如果是管理员，分配管理员角色
    if is_admin:
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if admin_role:
            db_user_role = UserRole(user_id=db_user.id, role_id=admin_role.id)
            db.add(db_user_role)
            db.commit()

    return db_user


def update_user(
    db: Session,
    user_id: int,
    username: str = None,
    email: str = None,
    is_active: bool = None,
    is_admin: bool = None
) -> Optional[User]:
    """更新用户信息"""
    from datetime import timezone
    db_user = get_user(db, user_id)
    if not db_user:
        return None

    if username is not None:
        db_user.username = username
    if email is not None:
        db_user.email = email
    if is_active is not None:
        db_user.is_active = is_active
    if is_admin is not None:
        db_user.is_admin = is_admin

    # 使用带时区的UTC时间
    db_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """删除用户"""
    db_user = get_user(db, user_id)
    if not db_user:
        return False

    db.delete(db_user)
    db.commit()
    return True


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """验证用户凭据"""
    user = get_user_by_username(db, username)
    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def update_last_login(db: Session, user_id: int) -> None:
    """更新用户最后登录时间"""
    from datetime import timezone
    db_user = get_user(db, user_id)
    if db_user:
        # 使用带时区的UTC时间
        db_user.last_login_at = datetime.now(timezone.utc)
        db.commit()


def create_default_admin(db: Session = None) -> User:
    """创建默认管理员用户"""
    from .database import SessionLocal
    if db is None:
        db = SessionLocal()

    # 检查是否已存在管理员
    admin_user = get_user_by_username(db, "admin")
    if admin_user:
        return admin_user

    # 创建默认管理员
    # 使用环境变量中的密码，如果没有则生成随机密码
    import secrets
    default_password = os.getenv("ADMIN_PASSWORD", None)
    if not default_password or default_password == "admin123":
        # 生成强密码
        default_password = secrets.token_urlsafe(12)
        print(f"⚠️  已生成新的管理员密码: {default_password}")
        print(f"⚠️  请使用此密码登录，并在生产环境中立即修改！")

    admin_user = create_user(
        db=db,
        username="admin",
        password=default_password,
        email="admin@example.com",
        is_admin=True
    )

    # 创建默认角色和权限
    _create_default_roles_and_permissions(db)

    return admin_user


# ========== 角色操作 ==========

def get_role(db: Session, role_id: int) -> Optional[Role]:
    """根据 ID 获取角色"""
    return db.query(Role).filter(Role.id == role_id).first()


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    """根据名称获取角色"""
    return db.query(Role).filter(Role.name == name).first()


def get_roles(db: Session, skip: int = 0, limit: int = 100) -> List[Role]:
    """获取角色列表"""
    return db.query(Role).offset(skip).limit(limit).all()


def create_role(db: Session, name: str, description: str = None) -> Role:
    """创建新角色"""
    db_role = Role(name=name, description=description)
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role


def assign_role_to_user(db: Session, user_id: int, role_id: int) -> bool:
    """为用户分配角色"""
    # 检查是否已存在
    existing = db.query(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.role_id == role_id
    ).first()

    if existing:
        return False

    user_role = UserRole(user_id=user_id, role_id=role_id)
    db.add(user_role)
    db.commit()
    return True


def remove_role_from_user(db: Session, user_id: int, role_id: int) -> bool:
    """移除用户角色"""
    user_role = db.query(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.role_id == role_id
    ).first()

    if not user_role:
        return False

    db.delete(user_role)
    db.commit()
    return True


# ========== 权限操作 ==========

def get_permission(db: Session, permission_id: int) -> Optional[Permission]:
    """根据 ID 获取权限"""
    return db.query(Permission).filter(Permission.id == permission_id).first()


def get_permissions(db: Session, skip: int = 0, limit: int = 100) -> List[Permission]:
    """获取权限列表"""
    return db.query(Permission).offset(skip).limit(limit).all()


def create_permission(
    db: Session,
    name: str,
    resource: str,
    action: str
) -> Permission:
    """创建新权限"""
    db_permission = Permission(name=name, resource=resource, action=action)
    db.add(db_permission)
    db.commit()
    db.refresh(db_permission)
    return db_permission


def assign_permission_to_role(db: Session, role_id: int, permission_id: int) -> bool:
    """为角色分配权限"""
    # 检查是否已存在
    existing = db.query(RolePermission).filter(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id
    ).first()

    if existing:
        return False

    role_permission = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(role_permission)
    db.commit()
    return True


def check_user_permission(
    db: Session,
    user_id: int,
    resource: str,
    action: str
) -> bool:
    """检查用户是否有指定权限"""
    # 管理员拥有所有权限
    user = get_user(db, user_id)
    if user and user.is_admin:
        return True

    # 检查用户角色权限
    permissions = db.query(Permission).join(RolePermission).join(Role).join(UserRole).filter(
        UserRole.user_id == user_id,
        Permission.resource == resource,
        Permission.action == action
    ).all()

    return len(permissions) > 0


# ========== 登录尝试操作 ==========

def record_login_attempt(
    db: Session,
    username: str,
    ip_address: str = None,
    success: bool = False,
    user_id: int = None
) -> LoginAttempt:
    """记录登录尝试"""
    attempt = LoginAttempt(
        user_id=user_id,
        username=username,
        ip_address=ip_address,
        success=success
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


def get_failed_login_attempts(
    db: Session,
    username: str,
    ip_address: str = None,
    minutes: int = 15
) -> List[LoginAttempt]:
    """获取指定时间内的失败登录尝试"""
    from datetime import timezone
    # 使用带时区的UTC时间
    since = datetime.now(timezone.utc) - timedelta(minutes=minutes)

    query = db.query(LoginAttempt).filter(
        LoginAttempt.username == username,
        LoginAttempt.success == False,
        LoginAttempt.created_at >= since
    )

    if ip_address:
        query = query.filter(LoginAttempt.ip_address == ip_address)

    return query.all()


def is_account_locked(db: Session, username: str, ip_address: str = None) -> bool:
    """检查账户是否被锁定（15分钟内失败5次）"""
    attempts = get_failed_login_attempts(db, username, ip_address)
    return len(attempts) >= 5


# ========== 会话操作 ==========

def create_session(
    db: Session,
    user_id: int,
    token: str,
    refresh_token: str = None,
    expires_in_minutes: int = 60,
    refresh_expires_in_days: int = 7,
    ip_address: str = None,
    user_agent: str = None
) -> Session:
    """创建用户会话"""
    from logger_config import logger
    from datetime import timezone
    # 使用带时区的UTC时间
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=expires_in_minutes)
    refresh_expires_at = None
    if refresh_token:
        refresh_expires_at = now + timedelta(days=refresh_expires_in_days)
    logger.info(f"[DEBUG] create_session called with user_id: {user_id}, token: {token[:50]}..., expires_at: {expires_at}")

    db_session = Session(
        user_id=user_id,
        token=token,
        refresh_token=refresh_token,
        expires_at=expires_at,
        refresh_expires_at=refresh_expires_at,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    logger.info(f"[DEBUG] Session created with ID: {db_session.id}")
    return db_session


def get_session(db: Session, token: str) -> Optional[Session]:
    """根据 token 获取会话"""
    from logger_config import logger
    from datetime import timezone
    logger.info(f"[DEBUG] get_session called with token: {token[:50]}...")
    # 使用带时区的UTC时间进行比较
    now = datetime.now(timezone.utc)
    session = db.query(Session).filter(
        Session.token == token,
        Session.expires_at > now
    ).first()
    logger.info(f"[DEBUG] get_session result: {session is not None}, expires_at: {session.expires_at if session else None}")
    return session


def delete_session(db: Session, token: str) -> bool:
    """删除会话"""
    session = get_session(db, token)
    if not session:
        return False

    db.delete(session)
    db.commit()
    return True


def delete_user_sessions(db: Session, user_id: int) -> int:
    """删除用户的所有会话"""
    count = db.query(Session).filter(Session.user_id == user_id).delete()
    db.commit()
    return count


def cleanup_expired_sessions(db: Session) -> int:
    """清理过期会话"""
    from datetime import timezone
    # 使用带时区的UTC时间进行比较
    now = datetime.now(timezone.utc)
    count = db.query(Session).filter(
        Session.expires_at < now
    ).delete()
    db.commit()
    return count


def get_session_by_refresh_token(db: Session, refresh_token: str) -> Optional[Session]:
    """根据刷新令牌获取会话"""
    from datetime import timezone
    # 使用带时区的UTC时间进行比较
    now = datetime.now(timezone.utc)
    session = db.query(Session).filter(
        Session.refresh_token == refresh_token,
        Session.refresh_expires_at > now
    ).first()
    return session


def refresh_session_tokens(
    db: Session,
    refresh_token: str,
    new_access_token: str,
    new_refresh_token: str = None
) -> Optional[Session]:
    """刷新会话令牌"""
    from datetime import timezone
    session = get_session_by_refresh_token(db, refresh_token)
    if not session:
        return None

    # 使用带时区的UTC时间
    now = datetime.now(timezone.utc)
    session.token = new_access_token
    if new_refresh_token:
        session.refresh_token = new_refresh_token
        session.refresh_expires_at = now + timedelta(days=7)
    session.expires_at = now + timedelta(minutes=60)
    db.commit()
    db.refresh(session)
    return session


# ========== 默认数据 ==========

def _create_default_roles_and_permissions(db: Session) -> None:
    """创建默认角色和权限"""
    # 创建默认角色
    roles = [
        {"name": "admin", "description": "系统管理员"},
        {"name": "user", "description": "普通用户"},
        {"name": "viewer", "description": "只读用户"}
    ]

    for role_data in roles:
        if not get_role_by_name(db, role_data["name"]):
            create_role(db, role_data["name"], role_data["description"])

    # 创建默认权限
    permissions = [
        {"name": "project:create", "resource": "project", "action": "create"},
        {"name": "project:read", "resource": "project", "action": "read"},
        {"name": "project:update", "resource": "project", "action": "update"},
        {"name": "project:delete", "resource": "project", "action": "delete"},
        {"name": "task:create", "resource": "task", "action": "create"},
        {"name": "task:read", "resource": "task", "action": "read"},
        {"name": "task:update", "resource": "task", "action": "update"},
        {"name": "task:delete", "resource": "task", "action": "delete"},
        {"name": "user:create", "resource": "user", "action": "create"},
        {"name": "user:read", "resource": "user", "action": "read"},
        {"name": "user:update", "resource": "user", "action": "update"},
        {"name": "user:delete", "resource": "user", "action": "delete"},
        {"name": "system:config", "resource": "system", "action": "config"}
    ]

    for perm_data in permissions:
        if not db.query(Permission).filter(Permission.name == perm_data["name"]).first():
            create_permission(db, perm_data["name"], perm_data["resource"], perm_data["action"])

    # 为管理员角色分配所有权限
    admin_role = get_role_by_name(db, "admin")
    if admin_role:
        all_permissions = db.query(Permission).all()
        for perm in all_permissions:
            assign_permission_to_role(db, admin_role.id, perm.id)
