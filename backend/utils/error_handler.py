"""
统一错误处理模块
提供全局错误处理和自定义异常类
"""
from typing import Optional, Dict, Any
from datetime import datetime
import traceback
from enum import Enum


class ErrorSeverity(Enum):
    """错误严重程度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCode(Enum):
    """错误代码"""
    # 通用错误 (1000-1999)
    UNKNOWN_ERROR = 1000
    VALIDATION_ERROR = 1001
    NOT_FOUND = 1002
    PERMISSION_DENIED = 1003
    RATE_LIMIT_EXCEEDED = 1004

    # Agent错误 (2000-2999)
    AGENT_NOT_FOUND = 2000
    AGENT_EXECUTION_FAILED = 2001
    AGENT_TIMEOUT = 2002
    AGENT_MEMORY_ERROR = 2003

    # LLM错误 (3000-3999)
    LLM_API_ERROR = 3000
    LLM_QUOTA_EXCEEDED = 3001
    LLM_INVALID_RESPONSE = 3002
    LLM_TIMEOUT = 3003

    # 数据库错误 (4000-4999)
    DATABASE_ERROR = 4000
    DATABASE_CONNECTION_ERROR = 4001
    DATABASE_QUERY_ERROR = 4002

    # WebSocket错误 (5000-5999)
    WEBSOCKET_CONNECTION_ERROR = 5000
    WEBSOCKET_SEND_ERROR = 5001
    WEBSOCKET_RECEIVE_ERROR = 5002

    # 项目错误 (6000-6999)
    PROJECT_NOT_FOUND = 6000
    PROJECT_ALREADY_EXISTS = 6001
    PROJECT_STATUS_INVALID = 6002
    PROJECT_GENERATION_FAILED = 6003

    # 记忆错误 (7000-7999)
    MEMORY_NOT_FOUND = 7000
    MEMORY_SAVE_FAILED = 7001
    MEMORY_RETRIEVE_FAILED = 7002


class MetaGPTError(Exception):
    """基础异常类"""

    def __init__(
        self,
        message: str,
        code: ErrorCode = ErrorCode.UNKNOWN_ERROR,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        self.message = message
        self.code = code
        self.severity = severity
        self.details = details or {}
        self.original_error = original_error
        self.timestamp = datetime.now()
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            "error": self.message,
            "code": self.code.value,
            "severity": self.severity.value,
            "timestamp": self.timestamp.isoformat()
        }
        if self.details:
            result["details"] = self.details
        return result

    def get_traceback(self) -> str:
        """获取异常堆栈"""
        if self.original_error:
            return traceback.format_exception(type(self.original_error), self.original_error, self.original_error.__traceback__)
        return traceback.format_exception(type(self), self, self.__traceback__)


class ValidationError(MetaGPTError):
    """验证错误"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code=ErrorCode.VALIDATION_ERROR,
            severity=ErrorSeverity.LOW,
            details=details
        )


class NotFoundError(MetaGPTError):
    """未找到错误"""
    def __init__(self, resource: str, identifier: str, details: Optional[Dict[str, Any]] = None):
        message = f"{resource} '{identifier}' not found"
        super().__init__(
            message=message,
            code=ErrorCode.NOT_FOUND,
            severity=ErrorSeverity.MEDIUM,
            details=details
        )


class PermissionError(MetaGPTError):
    """权限错误"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code=ErrorCode.PERMISSION_DENIED,
            severity=ErrorSeverity.HIGH,
            details=details
        )


class AgentError(MetaGPTError):
    """Agent执行错误"""
    def __init__(
        self,
        agent_name: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        full_message = f"Agent '{agent_name}': {message}"
        super().__init__(
            message=full_message,
            code=ErrorCode.AGENT_EXECUTION_FAILED,
            severity=ErrorSeverity.HIGH,
            details=details,
            original_error=original_error
        )


class LLMError(MetaGPTError):
    """LLM调用错误"""
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            code=ErrorCode.LLM_API_ERROR,
            severity=ErrorSeverity.HIGH,
            details=details,
            original_error=original_error
        )


class DatabaseError(MetaGPTError):
    """数据库错误"""
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            code=ErrorCode.DATABASE_ERROR,
            severity=ErrorSeverity.CRITICAL,
            details=details,
            original_error=original_error
        )


class WebSocketError(MetaGPTError):
    """WebSocket错误"""
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            code=ErrorCode.WEBSOCKET_CONNECTION_ERROR,
            severity=ErrorSeverity.MEDIUM,
            details=details,
            original_error=original_error
        )


class ProjectError(MetaGPTError):
    """项目错误"""
    def __init__(
        self,
        message: str,
        project_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        full_message = f"Project Error: {message}"
        if project_id:
            full_message += f" (ID: {project_id})"

        super().__init__(
            message=full_message,
            code=ErrorCode.PROJECT_GENERATION_FAILED,
            severity=ErrorSeverity.HIGH,
            details=details,
            original_error=original_error
        )


class ErrorHandler:
    """错误处理器"""

    @staticmethod
    def handle_exception(error: Exception, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """处理异常并返回标准化错误响应"""
        if isinstance(error, MetaGPTError):
            error_dict = error.to_dict()
        else:
            error_dict = {
                "error": str(error),
                "code": ErrorCode.UNKNOWN_ERROR.value,
                "severity": ErrorSeverity.MEDIUM.value,
                "timestamp": datetime.now().isoformat(),
                "type": type(error).__name__
            }

        if context:
            error_dict["context"] = context

        # 根据严重程度记录日志
        if isinstance(error, MetaGPTError):
            severity = error.severity
        else:
            severity = ErrorSeverity.MEDIUM

        ErrorHandler._log_error(error_dict, severity)

        return error_dict

    @staticmethod
    def _log_error(error_dict: Dict[str, Any], severity: ErrorSeverity):
        """根据严重程度记录错误"""
        import logging
        logger = logging.getLogger(__name__)

        log_message = f"Error: {error_dict.get('error')} (Code: {error_dict.get('code')})"

        if severity == ErrorSeverity.CRITICAL:
            logger.critical(log_message, extra={"error_details": error_dict})
        elif severity == ErrorSeverity.HIGH:
            logger.error(log_message, extra={"error_details": error_dict})
        elif severity == ErrorSeverity.MEDIUM:
            logger.warning(log_message, extra={"error_details": error_dict})
        else:
            logger.info(log_message, extra={"error_details": error_dict})

    @staticmethod
    def wrap_exception(error: Exception, context: Optional[str] = None) -> MetaGPTError:
        """将普通异常包装为MetaGPTError"""
        if isinstance(error, MetaGPTError):
            return error

        # 根据异常类型创建相应的错误
        error_type = type(error).__name__

        if "Connection" in error_type or "Database" in error_type:
            return DatabaseError(
                message=str(error),
                original_error=error
            )
        elif "Timeout" in error_type:
            return LLMError(
                message=f"Timeout: {str(error)}",
                original_error=error
            )
        else:
            return MetaGPTError(
                message=str(error),
                original_error=error
            )

    @staticmethod
    async def safe_execute(
        func,
        *args,
        error_message: str = "Operation failed",
        error_code: ErrorCode = ErrorCode.UNKNOWN_ERROR,
        **kwargs
    ):
        """安全执行函数，捕获并处理异常"""
        try:
            return await func(*args, **kwargs)
        except MetaGPTError:
            raise  # 重新抛出已知的MetaGPTError
        except Exception as e:
            raise MetaGPTError(
                message=error_message,
                code=error_code,
                original_error=e
            )
