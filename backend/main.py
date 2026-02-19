"""
智能软件工厂 - 后端主程序（重构版）
基于多 Agent 和 LLM 的自动化软件开发系统
"""

import sys
import builtins
from pathlib import Path
from dotenv import load_dotenv

# 先加载环境变量以获取 PYTHONUNBUFFERED
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# 启用无缓冲输出（在导入其他模块之前）
_original_print = builtins.print

def unbuffered_print(*args, **kwargs):
    kwargs.setdefault('flush', True)
    _original_print(*args, **kwargs)

builtins.print = unbuffered_print
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(line_buffering=True)

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from dotenv import load_dotenv
import os
from datetime import datetime
from contextlib import asynccontextmanager

from auth import auth_router, init_auth_db
from logger_config import logger
from database.database import db
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from contextlib import asynccontextmanager

# 导入路由
from routes import (
    projects_router,
    tasks_router,
    config_router,
    llm_router,
    templates_router,
    cache_router,
    audit_router,
    health_router,
    conversation_router,
    security_router,
    search_router,
    knowledge_router,
    collaboration_router,
    recommendation_router,
    meetings_router
)
from websocket import ConnectionManager, websocket_endpoint
from retry_manager import resume_project_execution

# ========== 全局变量 ==========
projects = {}
DEFAULT_OUTPUT_DIR = str(Path(__file__).parent.parent / "projects")
llm_client = None
manager = ConnectionManager()

# ========== 初始化 LLM 客户端 ==========
default_api_key = os.getenv("PROVIDER_OPENAI_API_KEY", "")
default_api_base = os.getenv("PROVIDER_OPENAI_API_BASE", "https://api.openai.com/v1")
default_model = os.getenv("PROVIDER_OPENAI_MODELS", "gpt-3.5-turbo").split(",")[0]

if not default_api_key or default_api_key == "you-key":
    default_api_key = os.getenv("PROVIDER_DEEPSEEK_API_KEY", "")
    default_api_base = os.getenv("PROVIDER_DEEPSEEK_API_BASE", "https://api.deepseek.com/v1")
    default_model = os.getenv("PROVIDER_DEEPSEEK_MODELS", "deepseek-chat").split(",")[0]

if default_api_key and default_api_key != "you-key":
    os.environ["OPENAI_API_KEY"] = default_api_key
    os.environ["OPENAI_API_BASE"] = default_api_base
    os.environ["LLM_MODEL"] = default_model

# 使用 llm_service.py 中的 init_llm_client 函数初始化 LLM 客户端
from llm import init_llm_client
llm_client = init_llm_client(allow_no_key=True)

# ========== lifespan 事件处理器 ==========
# 后台清理任务
async def start_background_tasks():
    """启动后台清理任务"""
    import asyncio
    from websocket.connection import project_tasks
    from datetime import timedelta

    async def cleanup_old_projects():
        """定期清理已完成的项目"""
        while True:
            try:
                await asyncio.sleep(3600)  # 每小时清理一次
                now = datetime.now()

                # 清理内存中的已完成项目（超过7天）
                projects_to_remove = []
                for pid, project in list(projects.items()):
                    if hasattr(project, 'status') and project.status == "completed":
                        completed_at = datetime.fromisoformat(project.completed_at) if project.completed_at else now
                        if (now - completed_at) > timedelta(days=7):
                            projects_to_remove.append(pid)
                            logger.info(f"清理已完成项目: {pid}")

                for pid in projects_to_remove:
                    if pid in projects:
                        del projects[pid]
                    # 清理WebSocket任务
                    if pid in project_tasks:
                        for task in project_tasks[pid]:
                            if not task.done():
                                task.cancel()
                        del project_tasks[pid]

            except Exception as e:
                logger.error(f"清理任务执行失败: {e}")

    # 启动清理任务
    asyncio.create_task(cleanup_old_projects())

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    init_auth_db()
    logger.info("认证数据库初始化完成")
    Path(DEFAULT_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    logger.info(f"输出目录已创建: {DEFAULT_OUTPUT_DIR}")

    # 初始化数据库
    await db.initialize()
    logger.info("数据库初始化完成")

    # 启动 WebSocket 心跳监控
    await manager.start_heartbeat_monitor()
    logger.info("WebSocket 心跳监控已启动")

    # 初始化缓存管理器并显示状态
    try:
        from cache import get_cache_manager
        cache_manager = get_cache_manager()
        if hasattr(cache_manager, '_use_memory_cache'):
            if cache_manager._use_memory_cache:
                logger.info("缓存初始化完成: 使用内存缓存")
            else:
                logger.info("缓存初始化完成: 使用 Redis 缓存")
        else:
            logger.info("缓存初始化完成")
    except Exception as e:
        logger.error(f"缓存初始化失败: {e}")

    # 启动后台清理任务
    await start_background_tasks()
    logger.info("后台清理任务已启动")

    yield

    # 关闭时执行
    logger.info("应用关闭")

# ========== 创建 FastAPI 应用 ==========
app = FastAPI(
    title="智能软件工厂 API",
    version="4.0.0",
    lifespan=lifespan
)

# ========== 配置全局变量 ==========
def setup_routes_globals():
    """设置路由的全局变量"""
    # 项目管理
    from routes.projects import projects_dict, DEFAULT_OUTPUT_DIR as projects_output_dir, init_manager
    projects_dict.clear()
    projects_dict.update(projects)
    projects_output_dir = DEFAULT_OUTPUT_DIR
    # 初始化manager
    init_manager(manager)

    # 健康检查
    from routes.health import set_globals as health_set_globals
    health_set_globals(llm_client, DEFAULT_OUTPUT_DIR)

    # 配置
    from routes.config import set_globals as config_set_globals
    config_set_globals(llm_client, DEFAULT_OUTPUT_DIR)

    # 任务
    from routes.tasks import set_globals as tasks_set_globals
    tasks_set_globals(projects, manager, DEFAULT_OUTPUT_DIR)

    # WebSocket
    from websocket.connection import set_globals
    set_globals(projects_dict, db, llm_client, DEFAULT_OUTPUT_DIR)

# ========== CORS 配置 ==========
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

setup_routes_globals()

# ========== 注册路由 ==========
app.include_router(auth_router)
app.include_router(health_router, tags=["系统"])
app.include_router(projects_router, prefix="/api/projects", tags=["项目管理"])
app.include_router(tasks_router, prefix="/api/tasks", tags=["任务管理"])
app.include_router(config_router, prefix="/api/config", tags=["配置管理"])
app.include_router(llm_router, prefix="/api/llm", tags=["LLM 配置"])
app.include_router(templates_router, prefix="/api/templates", tags=["模板管理"])
app.include_router(cache_router, prefix="/api/cache", tags=["缓存管理"])
app.include_router(audit_router, prefix="/api/audit", tags=["审计日志"])
app.include_router(conversation_router, prefix="/api/conversations", tags=["对话管理"])
app.include_router(security_router, tags=["安全管理"])
app.include_router(search_router, tags=["搜索管理"])
app.include_router(knowledge_router, tags=["知识库"])
app.include_router(collaboration_router, tags=["协作管理"])
app.include_router(recommendation_router, tags=["推荐管理"])
app.include_router(meetings_router, prefix="/api/meetings", tags=["会议管理"])

# ========== WebSocket ==========
from fastapi import APIRouter
ws_router = APIRouter(prefix="/api")

@ws_router.websocket("/ws/{project_id}")
async def websocket_route(websocket: WebSocket, project_id: str, token: str = None):
    await websocket_endpoint(websocket, project_id, token)

app.include_router(ws_router)

# ========== 静态文件托管（用于单容器部署） ==========
# 在单容器模式下，前端构建产物将托管在 /static 路径下
static_dir = Path(__file__).parent.parent / "frontend" / "dist"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir), html=True), name="static")
    logger.info(f"静态文件托管已启用: {static_dir}")

# ========== 主程序入口 ==========
if __name__ == "__main__":
    import uvicorn
    import asyncio

    print("""
    ==========================================
       MetaGPT v4.0.0 (Modular Architecture)
    ==========================================
       AI Agents:
       - Product Manager - Requirements & User Stories
       - Architect - System Architecture & Design
       - Engineer - Implementation & Testing
       - Project Manager - Coordination
    ==========================================
       Backend: http://localhost:8000
       API Docs: http://localhost:8000/docs
    ==========================================
    """)

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )
