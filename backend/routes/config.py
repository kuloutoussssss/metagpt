"""配置管理路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from pathlib import Path
import os
from auth import require_auth
from security import validate_model_name
from logger_config import logger

router = APIRouter()
llm_router = APIRouter()

# 全局变量
llm_client = None
DEFAULT_OUTPUT_DIR = ""


def set_globals(client, output_dir):
    """设置全局变量"""
    global llm_client, DEFAULT_OUTPUT_DIR
    llm_client = client
    DEFAULT_OUTPUT_DIR = output_dir


class LLMConfigRequest(BaseModel):
    api_base: str = "https://api.openai.com/v1"
    model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 2000


@router.get("/")
async def get_config():
    """获取配置信息"""
    return {
        "default_output_dir": DEFAULT_OUTPUT_DIR,
        "output_dir_exists": Path(DEFAULT_OUTPUT_DIR).exists(),
        "llm": {
            "model": llm_client.config.model if llm_client else "未配置",
            "api_base": llm_client.config.api_base if llm_client else "未配置",
            "has_api_key": bool(llm_client.config.api_key) if llm_client else False,
            "configured": bool(llm_client.config.api_key) if llm_client else False,
            "temperature": llm_client.config.temperature if llm_client else 0.7,
            "max_tokens": llm_client.config.max_tokens if llm_client else 2000
        }
    }


@router.post("/")
async def update_config(config: dict, current_user: str = Depends(require_auth)):
    """更新配置"""
    global DEFAULT_OUTPUT_DIR
    if "default_output_dir" in config:
        DEFAULT_OUTPUT_DIR = config["default_output_dir"]
        Path(DEFAULT_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    return {"message": "配置更新成功", "config": {"default_output_dir": DEFAULT_OUTPUT_DIR}}


@llm_router.post("/config")
async def update_llm_config(config: LLMConfigRequest, current_user: str = Depends(require_auth)):
    """更新 LLM 配置"""
    # 验证模型名称
    validated_model = validate_model_name(config.model)

    logger.info(f"用户 {current_user} 更新 LLM 配置: {validated_model}")

    # 根据 API Base 确定 API Key
    api_key = ""

    if config.api_base == os.getenv("PROVIDER_OPENAI_API_BASE", "https://api.openai.com/v1"):
        api_key = os.getenv("PROVIDER_OPENAI_API_KEY", "")
    elif config.api_base == os.getenv("PROVIDER_DEEPSEEK_API_BASE", "https://api.deepseek.com/v1"):
        api_key = os.getenv("PROVIDER_DEEPSEEK_API_KEY", "")
    elif config.api_base == os.getenv("PROVIDER_QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1"):
        api_key = os.getenv("PROVIDER_QWEN_API_KEY", "")
    elif config.api_base == os.getenv("PROVIDER_ZHIPU_API_BASE", "https://open.bigmodel.cn/api/paas/v4"):
        api_key = os.getenv("PROVIDER_ZHIPU_API_KEY", "")

    # 更新环境变量
    os.environ["OPENAI_API_KEY"] = api_key
    os.environ["OPENAI_API_BASE"] = config.api_base
    os.environ["LLM_MODEL"] = config.model
    os.environ["LLM_TEMPERATURE"] = str(config.temperature)
    os.environ["LLM_MAX_TOKENS"] = str(config.max_tokens)

    # 保存到 .env 文件
    env_path = Path(__file__).parent.parent.parent / ".env"
    existing_lines = []
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            existing_lines = f.readlines()

    updated_config = {
        "OPENAI_API_KEY": api_key,
        "OPENAI_API_BASE": config.api_base,
        "LLM_MODEL": config.model,
        "LLM_TEMPERATURE": str(config.temperature),
        "LLM_MAX_TOKENS": str(config.max_tokens),
        "LLM_TOP_P": "1.0",
        "LLM_FREQUENCY_PENALTY": "0.0",
        "LLM_PRESENCE_PENALTY": "0.0"
    }

    new_lines = []
    config_keys = set(updated_config.keys())
    updated_keys = set()

    for line in existing_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            new_lines.append(line)
        else:
            if '=' in line:
                key = line.split('=')[0].strip()
                if key in updated_config:
                    new_lines.append(f"{key}={updated_config[key]}\n")
                    updated_keys.add(key)
                else:
                    new_lines.append(line)

    for key, value in updated_config.items():
        if key not in updated_keys:
            new_lines.append(f"{key}={value}\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    # 重新初始化 LLM 客户端
    global llm_client
    from llm import init_llm_client
    llm_client = init_llm_client(force_reinit=True)

    return {
        "message": "LLM 配置已更新",
        "llm": {
            "model": llm_client.config.model,
            "api_base": llm_client.config.api_base
        }
    }


@llm_router.post("/test")
async def test_llm_config(config: LLMConfigRequest, current_user: str = Depends(require_auth)):
    """测试 LLM 配置"""
    try:
        api_key = ""

        if config.api_base == os.getenv("PROVIDER_OPENAI_API_BASE", "https://api.openai.com/v1"):
            api_key = os.getenv("PROVIDER_OPENAI_API_KEY", "")
        elif config.api_base == os.getenv("PROVIDER_DEEPSEEK_API_BASE", "https://api.deepseek.com/v1"):
            api_key = os.getenv("PROVIDER_DEEPSEEK_API_KEY", "")
        elif config.api_base == os.getenv("PROVIDER_QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1"):
            api_key = os.getenv("PROVIDER_QWEN_API_KEY", "")
        elif config.api_base == os.getenv("PROVIDER_ZHIPU_API_BASE", "https://open.bigmodel.cn/api/paas/v4"):
            api_key = os.getenv("PROVIDER_ZHIPU_API_KEY", "")

        if not api_key:
            api_key = llm_client.config.api_key if llm_client else ""

        from langchain_openai import ChatOpenAI
        test_client = ChatOpenAI(
            model=config.model,
            api_key=api_key,
            base_url=config.api_base,
            temperature=config.temperature,
            max_tokens=10,
        )

        from langchain_core.messages import HumanMessage
        response = await test_client.ainvoke([HumanMessage(content="Hello!")])

        return {
            "success": True,
            "message": "LLM 配置测试成功",
            "response": response.content
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"LLM 配置测试失败: {str(e)}"
        }


@llm_router.get("/providers")
async def get_llm_providers():
    """获取支持的 LLM 提供商（无需认证）"""
    try:
        providers = []

        # OpenAI
        if os.getenv("PROVIDER_OPENAI_NAME"):
            models_str = os.getenv("PROVIDER_OPENAI_MODELS", "gpt-3.5-turbo")
            models = [{"value": m.strip(), "label": m.strip()} for m in models_str.split(",")]
            api_key = os.getenv("PROVIDER_OPENAI_API_KEY", "")
            providers.append({
                "key": "openai",
                "name": os.getenv("PROVIDER_OPENAI_NAME"),
                "api_base": os.getenv("PROVIDER_OPENAI_API_BASE", "https://api.openai.com/v1"),
                "api_key": api_key if api_key != "you-key" else "",
                "models": models,
                "has_api_key": bool(api_key and api_key != "you-key")
            })

        # DeepSeek
        if os.getenv("PROVIDER_DEEPSEEK_NAME"):
            models_str = os.getenv("PROVIDER_DEEPSEEK_MODELS", "deepseek-chat")
            models = [{"value": m.strip(), "label": m.strip()} for m in models_str.split(",")]
            api_key = os.getenv("PROVIDER_DEEPSEEK_API_KEY", "")
            providers.append({
                "key": "deepseek",
                "name": os.getenv("PROVIDER_DEEPSEEK_NAME"),
                "api_base": os.getenv("PROVIDER_DEEPSEEK_API_BASE", "https://api.deepseek.com/v1"),
                "api_key": api_key if api_key != "you-key" else "",
                "models": models,
                "has_api_key": bool(api_key and api_key != "you-key")
            })

        # 通义千问
        if os.getenv("PROVIDER_QWEN_NAME"):
            models_str = os.getenv("PROVIDER_QWEN_MODELS", "qwen-turbo")
            models = [{"value": m.strip(), "label": m.strip()} for m in models_str.split(",")]
            api_key = os.getenv("PROVIDER_QWEN_API_KEY", "")
            providers.append({
                "key": "qwen",
                "name": os.getenv("PROVIDER_QWEN_NAME"),
                "api_base": os.getenv("PROVIDER_QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                "api_key": api_key if api_key != "you-key" else "",
                "models": models,
                "has_api_key": bool(api_key and api_key != "you-key")
            })

        # 智谱AI
        if os.getenv("PROVIDER_ZHIPU_NAME"):
            models_str = os.getenv("PROVIDER_ZHIPU_MODELS", "glm-4")
            models = [{"value": m.strip(), "label": m.strip()} for m in models_str.split(",")]
            api_key = os.getenv("PROVIDER_ZHIPU_API_KEY", "")
            providers.append({
                "key": "zhipu",
                "name": os.getenv("PROVIDER_ZHIPU_NAME"),
                "api_base": os.getenv("PROVIDER_ZHIPU_API_BASE", "https://open.bigmodel.cn/api/paas/v4"),
                "api_key": api_key if api_key != "you-key" else "",
                "models": models,
                "has_api_key": bool(api_key and api_key != "you-key")
            })

        if not providers:
            providers = [
                {
                    "key": "openai",
                    "name": "OpenAI",
                    "api_base": "https://api.openai.com/v1",
                    "models": [
                        {"value": "gpt-3.5-turbo", "label": "GPT-3.5 Turbo"},
                        {"value": "gpt-4", "label": "GPT-4"}
                    ],
                    "has_api_key": False
                }
            ]

        return {"providers": providers}
    except Exception as e:
        return {"providers": []}
