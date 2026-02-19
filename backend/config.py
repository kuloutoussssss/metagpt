"""
应用配置管理
使用 Pydantic Settings 进行配置验证和管理
"""
from pathlib import Path
from typing import List, Optional
from pydantic import Field, field_validator, SecretStr
from pydantic_settings import BaseSettings


class AppConfig(BaseSettings):
    """应用配置类"""

    # ========== 数据库配置 ==========
    database_path: str = Field(
        default="data/tasks.db",
        description="数据库文件路径"
    )
    database_pool_size: int = Field(
        default=10,
        ge=1,
        le=100,
        description="数据库连接池大小"
    )
    database_timeout: int = Field(
        default=30,
        ge=5,
        le=300,
        description="数据库超时时间（秒）"
    )

    # ========== JWT 配置 ==========
    jwt_secret_key: SecretStr = Field(
        default=...,
        min_length=32,
        description="JWT 密钥（至少32字符）"
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="JWT 签名算法"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        ge=5,
        le=120,
        description="访问令牌过期时间（分钟）"
    )
    refresh_token_expire_days: int = Field(
        default=7,
        ge=1,
        le=30,
        description="刷新令牌过期时间（天）"
    )

    # ========== LLM 配置 ==========
    provider_openai_api_key: SecretStr = Field(
        default="",
        description="OpenAI API 密钥"
    )
    provider_openai_api_base: str = Field(
        default="https://api.openai.com/v1",
        description="OpenAI API 基础 URL"
    )
    provider_openai_models: str = Field(
        default="gpt-3.5-turbo,gpt-4",
        description="OpenAI 可用模型"
    )

    provider_deepseek_api_key: SecretStr = Field(
        default="",
        description="DeepSeek API 密钥"
    )
    provider_deepseek_api_base: str = Field(
        default="https://api.deepseek.com/v1",
        description="DeepSeek API 基础 URL"
    )
    provider_deepseek_models: str = Field(
        default="deepseek-chat,deepseek-coder",
        description="DeepSeek 可用模型"
    )

    # ========== WebSocket 配置 ==========
    ws_port: int = Field(
        default=8000,
        ge=1024,
        le=65535,
        description="WebSocket 端口"
    )
    ws_heartbeat_interval: int = Field(
        default=30,
        ge=10,
        le=300,
        description="WebSocket 心跳间隔（秒）"
    )
    ws_max_connections: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="最大 WebSocket 连接数"
    )

    # ========== CORS 配置 ==========
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="允许的 CORS 源"
    )

    # ========== 缓存配置 ==========
    cache_ttl_hours: int = Field(
        default=24,
        ge=1,
        le=168,
        description="缓存过期时间（小时）"
    )
    cache_dir: str = Field(
        default="data/cache",
        description="缓存目录"
    )
    cache_max_size: int = Field(
        default=1000,
        ge=10,
        le=10000,
        description="最大缓存条目数"
    )

    # ========== Redis 配置 ==========
    redis_host: str = Field(
        default="localhost",
        description="Redis 主机地址"
    )
    redis_port: int = Field(
        default=6379,
        ge=1,
        le=65535,
        description="Redis 端口"
    )
    redis_db: int = Field(
        default=0,
        ge=0,
        le=15,
        description="Redis 数据库编号"
    )
    redis_password: SecretStr = Field(
        default="",
        description="Redis 密码（可选）"
    )
    redis_ttl_seconds: int = Field(
        default=86400,
        ge=60,
        le=604800,
        description="Redis 缓存过期时间（秒），默认 24 小时"
    )
    redis_max_connections: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Redis 最大连接数"
    )

    # ========== 日志配置 ==========
    log_level: str = Field(
        default="INFO",
        description="日志级别"
    )
    log_file: str = Field(
        default="logs/app.log",
        description="日志文件路径"
    )
    log_max_size_mb: int = Field(
        default=10,
        ge=1,
        le=100,
        description="单个日志文件最大大小（MB）"
    )
    log_backup_count: int = Field(
        default=5,
        ge=1,
        le=20,
        description="日志备份文件数量"
    )

    # ========== 限流配置 ==========
    rate_limit_requests: int = Field(
        default=100,
        ge=10,
        le=1000,
        description="速率限制请求数"
    )
    rate_limit_period: int = Field(
        default=60,
        ge=10,
        le=600,
        description="速率限制周期（秒）"
    )
    rate_limit_per_ip: int = Field(
        default=10,
        ge=1,
        le=100,
        description="单 IP 速率限制"
    )

    # ========== 文件上传配置 ==========
    max_file_size_mb: int = Field(
        default=10,
        ge=1,
        le=100,
        description="最大文件上传大小（MB）"
    )
    allowed_file_types: List[str] = Field(
        default=[".py", ".js", ".jsx", ".ts", ".tsx", ".md", ".json"],
        description="允许的文件类型"
    )

    # ========== Agent 配置 ==========
    agent_names: List[str] = Field(
        default=["张明", "李华", "王伟", "刘芳", "赵敏"],
        description="Agent 名称列表"
    )

    # ========== 项目配置 ==========
    project_output_dir: str = Field(
        default="projects",
        description="项目输出目录"
    )
    max_concurrent_projects: int = Field(
        default=5,
        ge=1,
        le=20,
        description="最大并发项目数"
    )

    @field_validator('database_path')
    @classmethod
    def validate_database_path(cls, v):
        """验证数据库路径"""
        path = Path(v)
        # 确保父目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        return v

    @field_validator('jwt_secret_key')
    @classmethod
    def validate_jwt_secret(cls, v):
        """验证 JWT 密钥强度"""
        secret = v.get_secret_value()
        if len(secret) < 32:
            raise ValueError("JWT secret key must be at least 32 characters")
        # 检查是否包含字母、数字和特殊字符
        has_letter = any(c.isalpha() for c in secret)
        has_digit = any(c.isdigit() for c in secret)
        has_special = any(not c.isalnum() for c in secret)
        if not (has_letter and has_digit and has_special):
            raise ValueError(
                "JWT secret key must contain letters, numbers, and special characters"
            )
        return v

    @field_validator('log_level')
    @classmethod
    def validate_log_level(cls, v):
        """验证日志级别"""
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()

    @field_validator('allowed_origins')
    @classmethod
    def validate_origins(cls, v):
        """验证 CORS 源"""
        if not v:
            raise ValueError("At least one allowed origin must be specified")
        for origin in v:
            if not origin.startswith(('http://', 'https://')):
                raise ValueError(f"Invalid origin: {origin}")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # 忽略额外的环境变量


# 创建全局配置实例
config = AppConfig()

# 导出常用配置
DATABASE_PATH = config.database_path
JWT_SECRET_KEY = config.jwt_secret_key
JWT_ALGORITHM = config.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = config.access_token_expire_minutes
REFRESH_TOKEN_EXPIRE_DAYS = config.refresh_token_expire_days

LOG_LEVEL = config.log_level
LOG_FILE = config.log_file

RATE_LIMIT_REQUESTS = config.rate_limit_requests
RATE_LIMIT_PERIOD = config.rate_limit_period
