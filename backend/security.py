"""
安全增强模块
提供速率限制、请求验证、XSS 防护等安全功能
"""
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from functools import wraps
from typing import Optional, Callable, Any
import os
import time
import re
import hashlib
import secrets
from collections import defaultdict
from logger_config import logger


# ========== 速率限制 ==========
class RateLimiter:
    """基于内存的速率限制器"""

    def __init__(self, max_requests: int, period: int):
        """
        初始化速率限制器

        Args:
            max_requests: 最大请求数
            period: 时间周期（秒）
        """
        self.max_requests = max_requests
        self.period = period
        self.requests = defaultdict(list)

    def is_allowed(self, key: str) -> bool:
        """
        检查是否允许请求

        Args:
            key: 限制键（通常是 IP 或用户 ID）

        Returns:
            bool: 是否允许请求
        """
        now = time.time()
        # 清理过期记录
        self.requests[key] = [
            timestamp for timestamp in self.requests[key]
            if now - timestamp < self.period
        ]

        # 检查请求数
        if len(self.requests[key]) >= self.max_requests:
            logger.warning(f"Rate limit exceeded for key: {key}")
            return False

        # 记录请求
        self.requests[key].append(now)
        return True

    def reset(self, key: str):
        """重置指定键的限制"""
        if key in self.requests:
            del self.requests[key]


# 全局限流器实例
api_limiter = None  # 将在 main.py 中初始化
ip_limiter = None   # 将在 main.py 中初始化


def rate_limit(max_requests: int, period: int, key_func: Optional[Callable] = None):
    """
    速率限制装饰器

    Args:
        max_requests: 最大请求数
        period: 时间周期（秒）
        key_func: 生成限制键的函数（默认使用客户端 IP）
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            # 生成限制键
            if key_func:
                key = key_func(request)
            else:
                key = request.client.host

            # 检查速率限制
            limiter = RateLimiter(max_requests, period)
            if not limiter.is_allowed(key):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"请求过于频繁，请 {period} 秒后再试"
                )

            return await func(request, *args, **kwargs)
        return wrapper
    return decorator


# ========== 请求验证 ==========

def validate_requirement(requirement: str) -> str:
    """
    验证并清理用户需求

    Args:
        requirement: 用户需求字符串

    Returns:
        str: 清理后的需求
    """
    if not requirement or not requirement.strip():
        raise ValueError("需求不能为空")

    # 清理前后空格
    requirement = requirement.strip()

    # 限制长度（防止超长输入）
    if len(requirement) > 10000:
        raise ValueError("需求过长，最多支持10000个字符")

    # 检测潜在的 XSS 攻击
    if detect_xss(requirement):
        raise ValueError("需求包含不安全内容")

    return requirement


def validate_file_name(file_name: str) -> bool:
    """
    验证文件名是否安全

    Args:
        file_name: 文件名

    Returns:
        bool: 是否有效
    """
    # 检查文件名长度
    if len(file_name) > 255:
        return False

    # 检查路径遍历攻击
    if '..' in file_name or file_name.startswith('/') or file_name.startswith('\\'):
        return False

    # 检查文件扩展名
    allowed_extensions = ['.py', '.js', '.jsx', '.ts', '.tsx', '.md', '.json']
    if not any(file_name.endswith(ext) for ext in allowed_extensions):
        return False

    # 检查特殊字符
    if not re.match(r'^[\w\u4e00-\u9fa5\-.]+$', file_name):
        return False

    return True


def validate_project_id(project_id: str) -> str:
    """
    验证项目 ID 格式

    Args:
        project_id: 项目 ID

    Returns:
        str: 验证后的项目ID

    Raises:
        ValueError: 如果项目ID格式无效
    """
    # 检查格式：proj_YYYYMMDDHHMMSS 或 UUID
    if re.match(r'^proj_\d{14}$', project_id):
        return project_id
    if re.match(r'^[a-f0-9-]{36}$', project_id.lower()):
        return project_id
    # 允许旧格式的项目 ID（如 test_project）
    if re.match(r'^[a-zA-Z0-9_]{3,50}$', project_id):
        return project_id
    raise ValueError("无效的项目ID格式")


def validate_input_length(input_str: str, max_length: int) -> bool:
    """
    验证输入长度

    Args:
        input_str: 输入字符串
        max_length: 最大长度

    Returns:
        bool: 是否有效
    """
    return len(input_str) <= max_length


def validate_model_name(model: str) -> str:
    """
    验证并清理 LLM 模型名称

    Args:
        model: 模型名称

    Returns:
        str: 清理后的模型名称

    Raises:
        ValueError: 如果模型名称无效
    """
    if not model or not model.strip():
        raise ValueError("模型名称不能为空")

    # 清理前后空格
    model = model.strip()

    # 限制长度
    if len(model) > 100:
        raise ValueError("模型名称过长")

    # 检查特殊字符（只允许字母、数字、连字符、下划线、点）
    if not re.match(r'^[a-zA-Z0-9\-_.]+$', model):
        raise ValueError("模型名称包含非法字符")

    return model


# ========== XSS 防护 ==========

def sanitize_html(input_str: str) -> str:
    """
    简单的 HTML 清理（防止 XSS）

    Args:
        input_str: 输入字符串

    Returns:
        str: 清理后的字符串
    """
    if not input_str:
        return input_str

    # 转义常见的 HTML 特殊字符
    html_escape_table = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#x27;',
        '/': '&#x2F;'
    }

    return ''.join(html_escape_table.get(c, c) for c in input_str)


def detect_xss(input_str: str) -> bool:
    """
    检测潜在的 XSS 攻击

    Args:
        input_str: 输入字符串

    Returns:
        bool: 是否检测到 XSS
    """
    xss_patterns = [
        r'<script[^>]*>',
        r'javascript:',
        r'on\w+\s*=',
        r'eval\s*\(',
        r'expression\s*\(',
        r'@import\s*',
    ]

    for pattern in xss_patterns:
        if re.search(pattern, input_str, re.IGNORECASE):
            logger.warning(f"XSS detected in input: {input_str[:50]}...")
            return True

    return False


# ========== CSRF 防护 ==========

def generate_csrf_token() -> str:
    """
    生成 CSRF Token

    Returns:
        str: CSRF Token
    """
    return secrets.token_hex(32)


def verify_csrf_token(token: str, stored_token: str) -> bool:
    """
    验证 CSRF Token

    Args:
        token: 提交的 token
        stored_token: 存储的 token

    Returns:
        bool: 是否有效
    """
    if not token or not stored_token:
        return False
    return secrets.compare_digest(token, stored_token)


# ========== 密码安全 ==========

def hash_password(password: str) -> str:
    """
    哈希密码

    Args:
        password: 明文密码

    Returns:
        str: 哈希后的密码
    """
    # 使用 PBKDF2 哈希算法
    import hashlib
    salt = secrets.token_hex(16)
    hash_value = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return f"{salt}${hash_value.hex()}"


def verify_password(password: str, hashed_password: str) -> bool:
    """
    验证密码

    Args:
        password: 明文密码
        hashed_password: 哈希后的密码

    Returns:
        bool: 是否匹配
    """
    try:
        import hashlib
        salt, hash_value = hashed_password.split('$')
        computed_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        return secrets.compare_digest(computed_hash.hex(), hash_value)
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


def is_strong_password(password: str) -> bool:
    """
    检查密码强度

    Args:
        password: 密码

    Returns:
        bool: 是否强密码
    """
    if len(password) < 8:
        return False

    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)

    return all([has_upper, has_lower, has_digit, has_special])


# ========== 请求大小限制 ==========

def validate_request_size(request: Request, max_size_mb: int) -> None:
    """
    验证请求大小

    Args:
        request: FastAPI 请求对象
        max_size_mb: 最大大小（MB）

    Raises:
        HTTPException: 请求过大
    """
    content_length = request.headers.get('content-length')
    if content_length:
        size_bytes = int(content_length)
        max_bytes = max_size_mb * 1024 * 1024
        if size_bytes > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"请求过大，最大允许 {max_size_mb}MB"
            )


# ========== IP 白名单/黑名单 ==========

class IPFilter:
    """IP 过滤器"""

    def __init__(self, storage_path: str = None):
        self.whitelist = set()
        self.blacklist = set()
        self.storage_path = storage_path or os.getenv("IP_FILTER_STORAGE_PATH", "backend/data/ip_filter.json")
        self.load_from_env()
        self.load_from_storage()

    def load_from_env(self):
        """从环境变量加载 IP 列表"""
        # 加载白名单
        whitelist_enabled = os.getenv("IP_WHITELIST_ENABLED", "false").lower() == "true"
        if whitelist_enabled:
            whitelist_ips = os.getenv("IP_WHITELIST", "").split(",")
            for ip in whitelist_ips:
                ip = ip.strip()
                if ip:
                    self.whitelist.add(ip)
            logger.info(f"从环境变量加载了 {len(self.whitelist)} 个白名单 IP")

        # 加载黑名单
        blacklist_enabled = os.getenv("IP_BLACKLIST_ENABLED", "false").lower() == "true"
        if blacklist_enabled:
            blacklist_ips = os.getenv("IP_BLACKLIST", "").split(",")
            for ip in blacklist_ips:
                ip = ip.strip()
                if ip:
                    self.blacklist.add(ip)
            logger.info(f"从环境变量加载了 {len(self.blacklist)} 个黑名单 IP")

    def load_from_storage(self):
        """从存储文件加载 IP 列表"""
        try:
            if os.path.exists(self.storage_path):
                import json
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.whitelist = set(data.get('whitelist', []))
                    self.blacklist = set(data.get('blacklist', []))
                    logger.info(f"从存储文件加载了 {len(self.whitelist)} 个白名单 IP 和 {len(self.blacklist)} 个黑名单 IP")
        except Exception as e:
            logger.error(f"加载 IP 过滤器存储文件失败: {e}")

    def save_to_storage(self):
        """保存 IP 列表到存储文件"""
        try:
            import json
            from pathlib import Path
            # 确保目录存在
            Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'whitelist': list(self.whitelist),
                    'blacklist': list(self.blacklist)
                }, f, indent=2, ensure_ascii=False)
            logger.info("IP 过滤器列表已保存到存储文件")
        except Exception as e:
            logger.error(f"保存 IP 过滤器存储文件失败: {e}")

    def add_to_whitelist(self, ip: str):
        """添加到白名单"""
        self.whitelist.add(ip)
        self.save_to_storage()

    def add_to_blacklist(self, ip: str):
        """添加到黑名单"""
        self.blacklist.add(ip)
        self.save_to_storage()

    def remove_from_whitelist(self, ip: str):
        """从白名单移除"""
        if ip in self.whitelist:
            self.whitelist.remove(ip)
            self.save_to_storage()

    def remove_from_blacklist(self, ip: str):
        """从黑名单移除"""
        if ip in self.blacklist:
            self.blacklist.remove(ip)
            self.save_to_storage()

    def is_allowed(self, ip: str) -> bool:
        """
        检查 IP 是否允许访问

        Args:
            ip: IP 地址

        Returns:
            bool: 是否允许
        """
        # 优先检查黑名单
        if ip in self.blacklist:
            logger.warning(f"IP blocked by blacklist: {ip}")
            return False

        # 如果有白名单，检查白名单
        if self.whitelist:
            if ip not in self.whitelist:
                logger.warning(f"IP not in whitelist: {ip}")
                return False

        return True


# 全局 IP 过滤器
ip_filter = IPFilter()


# ========== 安全头 ==========

def get_security_headers() -> dict:
    """
    获取安全响应头

    Returns:
        dict: 安全头字典
    """
    return {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Content-Security-Policy": "default-src 'self'",
        "Referrer-Policy": "strict-origin-when-cross-origin"
    }
