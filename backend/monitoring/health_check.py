"""
健康检查增强模块
提供全面的系统健康检查
"""

import asyncio
import logging
import os
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class HealthStatus:
    """健康状态"""

    status: str  # healthy, degraded, unhealthy
    timestamp: str
    version: str
    checks: Dict[str, Dict[str, Any]]


class HealthChecker:
    """健康检查器"""

    def __init__(
        self,
        app_name: str = "MetaGPT",
        app_version: str = "1.0.0"
    ):
        self.app_name = app_name
        self.app_version = app_version
        self.checkers: Dict[str, callable] = {}
        self._register_default_checkers()

    def _register_default_checkers(self):
        """注册默认检查器"""
        self.register_checker("database", self._check_database)
        self.register_checker("filesystem", self._check_filesystem)
        self.register_checker("memory", self._check_memory)
        self.register_checker("websocket", self._check_websocket)
        self.register_checker("llm", self._check_llm)

    def register_checker(self, name: str, checker: callable):
        """注册检查器"""
        self.checkers[name] = checker
        logger.info(f"[健康检查] 注册检查器: {name}")

    async def check(self, include_all: bool = False) -> HealthStatus:
        """
        执行健康检查

        Args:
            include_all: 是否包含所有检查器

        Returns:
            HealthStatus: 健康状态
        """
        checks = {}
        overall_status = "healthy"

        for name, checker in self.checkers.items():
            if not include_all and name not in ["database", "filesystem"]:
                continue

            try:
                result = await checker()
                checks[name] = result

                if result["status"] == "unhealthy":
                    overall_status = "unhealthy"
                elif result["status"] == "degraded" and overall_status == "healthy":
                    overall_status = "degraded"

            except Exception as e:
                logger.error(f"[健康检查] 检查器 {name} 失败: {e}")
                checks[name] = {
                    "status": "unhealthy",
                    "error": str(e),
                    "message": "检查器执行失败"
                }
                overall_status = "unhealthy"

        return HealthStatus(
            status=overall_status,
            timestamp=datetime.now().isoformat(),
            version=self.app_version,
            checks=checks
        )

    async def _check_database(self) -> Dict[str, Any]:
        """检查数据库连接"""
        try:
            from database import get_db
            db = get_db()

            # 测试连接
            start_time = time.time()
            await db.get_project("test")
            duration = time.time() - start_time

            return {
                "status": "healthy",
                "message": "数据库连接正常",
                "latency_ms": round(duration * 1000, 2),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": "数据库连接失败",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def _check_filesystem(self) -> Dict[str, Any]:
        """检查文件系统"""
        try:
            # 检查数据目录
            data_dir = os.getenv("DATA_DIR", "backend/data")

            # 检查写入权限
            test_file = os.path.join(data_dir, ".health_check")
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)

            # 检查磁盘空间
            import shutil
            total, used, free = shutil.disk_usage(data_dir)
            free_percent = (free / total) * 100

            if free_percent < 10:
                return {
                    "status": "degraded",
                    "message": "磁盘空间不足",
                    "free_percent": round(free_percent, 2),
                    "timestamp": datetime.now().isoformat()
                }

            return {
                "status": "healthy",
                "message": "文件系统正常",
                "free_percent": round(free_percent, 2),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": "文件系统检查失败",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def _check_memory(self) -> Dict[str, Any]:
        """检查内存使用"""
        try:
            import psutil

            # 获取内存信息
            memory = psutil.virtual_memory()
            memory_percent = memory.percent

            if memory_percent > 90:
                return {
                    "status": "unhealthy",
                    "message": "内存使用过高",
                    "percent": memory_percent,
                    "timestamp": datetime.now().isoformat()
                }
            elif memory_percent > 80:
                return {
                    "status": "degraded",
                    "message": "内存使用较高",
                    "percent": memory_percent,
                    "timestamp": datetime.now().isoformat()
                }

            return {
                "status": "healthy",
                "message": "内存使用正常",
                "percent": memory_percent,
                "timestamp": datetime.now().isoformat()
            }
        except ImportError:
            return {
                "status": "unknown",
                "message": "psutil 未安装",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": "内存检查失败",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def _check_websocket(self) -> Dict[str, Any]:
        """检查 WebSocket 服务"""
        try:
            from websocket import get_manager
            manager = get_manager()

            stats = manager.get_connection_stats()
            active_connections = stats.get("total_connections", 0)

            return {
                "status": "healthy",
                "message": "WebSocket 服务正常",
                "active_connections": active_connections,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": "WebSocket 检查失败",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def _check_llm(self) -> Dict[str, Any]:
        """检查 LLM 服务"""
        try:
            from llm import llm_client
            config = llm_client.config

            return {
                "status": "healthy",
                "message": "LLM 配置正常",
                "model": config.model,
                "provider": config.api_key[:10] + "***" if config.api_key else "none",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "degraded",
                "message": "LLM 检查失败",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# 全局健康检查器
_global_health_checker: Optional[HealthChecker] = None


def get_health_checker() -> HealthChecker:
    """获取全局健康检查器"""
    global _global_health_checker
    if _global_health_checker is None:
        _global_health_checker = HealthChecker()
    return _global_health_checker


def init_health_checker(
    app_name: str = "MetaGPT",
    app_version: str = "1.0.0"
) -> HealthChecker:
    """初始化健康检查器"""
    global _global_health_checker
    _global_health_checker = HealthChecker(app_name, app_version)
    return _global_health_checker


# FastAPI 端点辅助函数
async def health_check_endpoint(include_all: bool = False) -> Dict[str, Any]:
    """健康检查端点"""
    checker = get_health_checker()
    status = await checker.check(include_all)
    return asdict(status)


async def liveness_check() -> Dict[str, Any]:
    """存活检查（简单）"""
    return {
        "status": "alive",
        "timestamp": datetime.now().isoformat()
    }


async def readiness_check() -> Dict[str, Any]:
    """就绪检查（依赖服务）"""
    checker = get_health_checker()
    # 只检查关键依赖
    status = await checker.check(include_all=False)

    # 如果有不可用的关键服务，返回未就绪
    critical_checks = ["database", "filesystem"]
    for check_name in critical_checks:
        if check_name in status.checks:
            if status.checks[check_name]["status"] == "unhealthy":
                return {
                    "status": "not_ready",
                    "timestamp": datetime.now().isoformat(),
                    "reason": f"{check_name} 不可用"
                }

    return {
        "status": "ready",
        "timestamp": datetime.now().isoformat()
    }


# 定期健康检查任务
async def periodic_health_check(interval: int = 60):
    """定期健康检查任务"""

    checker = get_health_checker()

    while True:
        try:
            status = await checker.check(include_all=False)

            if status.status != "healthy":
                logger.warning(
                    f"[健康检查] 系统状态: {status.status}"
                )

            await asyncio.sleep(interval)

        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"[健康检查] 定期检查失败: {e}")
            await asyncio.sleep(interval)
