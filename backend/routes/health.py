"""健康检查路由"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

# 全局变量
llm_client = None
DEFAULT_OUTPUT_DIR = ""


def set_globals(client, output_dir):
    """设置全局变量"""
    global llm_client, DEFAULT_OUTPUT_DIR
    llm_client = client
    DEFAULT_OUTPUT_DIR = output_dir


@router.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用智能软件工厂",
        "version": "4.0.0",
        "description": "基于多 Agent 和 LLM 的自动化软件开发系统",
        "llm_model": llm_client.config.model if llm_client else "未配置",
        "features": [
            "多 Agent 协作",
            "LLM 智能生成",
            "实时进度跟踪",
            "文件自动保存"
        ]
    }


@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents_count": 4,
        "output_dir": DEFAULT_OUTPUT_DIR,
        "llm": {
            "model": llm_client.config.model if llm_client else "未配置",
            "api_base": llm_client.config.api_base if llm_client else "未配置"
        }
    }
