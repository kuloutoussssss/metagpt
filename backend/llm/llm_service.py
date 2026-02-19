"""
大语言模型服务
支持 OpenAI 兼容的 API（包括国内 DeepSeek、通义千问等）
"""

import os
from typing import List, Dict, Optional, AsyncGenerator
from pathlib import Path
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
import sys
from pathlib import Path as PathlibPath
sys.path.insert(0, str(PathlibPath(__file__).parent.parent))
from utils.retry_utils import retry_llm_call


class LLMConfig:
    """LLM 配置"""

    # 从环境变量读取
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        self.model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "2000"))
        self.top_p = float(os.getenv("LLM_TOP_P", "1.0"))
        self.frequency_penalty = float(os.getenv("LLM_FREQUENCY_PENALTY", "0.0"))
        self.presence_penalty = float(os.getenv("LLM_PRESENCE_PENALTY", "0.0"))
        
        print(f"[DEBUG] API Key 长度: {len(self.api_key)}")
        print(f"[DEBUG] API Base: {self.api_base}")
        print(f"[DEBUG] Model: {self.model}")


class LLMService:
    """大语言模型服务类"""

    def __init__(self, config: Optional[LLMConfig] = None, allow_no_key: bool = False):
        """初始化 LLM 服务"""
        self.config = config or LLMConfig()

        # 验证配置 - 必须提供 API Key
        if not allow_no_key and not self.config.api_key:
            raise ValueError(
                "必须配置 LLM API Key 才能使用 LLM 服务。\n"
                "请在以下位置之一配置：\n"
                "1. 前端设置页面：点击右上角设置图标，配置 AI 参数\n"
                "2. 创建 .env 文件，添加: PROVIDER_OPENAI_API_KEY=your_api_key\n"
                "3. 设置环境变量: export PROVIDER_OPENAI_API_KEY=your_api_key\n\n"
                "支持的 LLM 提供商：\n"
                "- OpenAI: https://api.openai.com/v1\n"
                "- DeepSeek: https://api.deepseek.com/v1\n"
                "- 通义千问: https://dashscope.aliyuncs.com/compatible-mode/v1\n"
                "- 智谱 AI: https://open.bigmodel.cn/api/paas/v4"
            )

        # 如果有 API Key，初始化客户端
        if self.config.api_key:
            try:
                import httpx
                # ChatOpenAI 支持异步方法，无需 AsyncClient
                self.client = ChatOpenAI(
                    model=self.config.model,
                    api_key=self.config.api_key,
                    base_url=self.config.api_base,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                    top_p=self.config.top_p,
                    frequency_penalty=self.config.frequency_penalty,
                    presence_penalty=self.config.presence_penalty,
                    timeout=300  # 5分钟超时
                )
                print(f"[OK] LLM 服务已初始化: {self.config.model}")
            except Exception as e:
                raise ValueError(f"LLM 初始化失败: {e}，请检查 API 配置")
        else:
            print("[WARN] LLM 服务未初始化（未配置 API Key），请在设置中选择提供商")

    @retry_llm_call(max_retries=3)
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """生成文本 - 带自动重试机制"""
        messages = []
        if system_prompt:
            messages.append(("system", system_prompt))
        messages.append(("user", prompt))

        response = await self.client.ainvoke(messages)
        # LangChain 返回 AIMessage，使用 content 属性
        if hasattr(response, 'content'):
            return response.content
        else:
            return str(response)

    @retry_llm_call(max_retries=3)
    async def generate_chunked(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        chunk_size: int = 2000,
        overlap: int = 100,
        continue_marker: bool = True,
        max_chunks: int = 10
    ) -> str:
        """分段生成长文本，避免单次响应截断

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            chunk_size: 每段目标token数
            overlap: 段落重叠长度（保持上下文连续性）
            continue_marker: 是否添加继续标记
            max_chunks: 最大段数

        Returns:
            完整的生成文本
        """
        # 添加分段生成指令到系统提示
        chunked_system = system_prompt or ""
        if continue_marker:
            chunked_system += "\n\n重要指令：如果内容很长，请在段落末尾标注'[待继续]'，我会要求你继续生成。如果内容已完整，请在结尾标注'[生成完成]'。"

        first_chunk = await self.generate(prompt, chunked_system)

        # 如果第一段已经很短或没有继续标记，直接返回
        if len(first_chunk) < chunk_size * 0.8 or "[待继续]" not in first_chunk:
            # 移除继续标记
            return first_chunk.replace("[待继续]", "").strip()

        full_content = first_chunk.replace("[待继续]", "").strip()
        context_so_far = full_content[-overlap:] if overlap > 0 else ""

        # 持续生成直到完成
        iteration = 0

        while "[待继续]" in full_content or iteration == 0:
            iteration += 1
            if iteration >= max_chunks:
                print(f"[警告] 已达到最大段数 {max_chunks}，停止生成")
                break

            continue_prompt = f"""
请继续生成上面的内容。这是上下文摘要：

{context_so_far[-500:]}

请从上面的断点处继续生成，保持内容的连贯性。如果内容已完整，请在结尾标注'[生成完成]'。
"""

            next_chunk = await self.generate(continue_prompt, chunked_system)
            next_chunk = next_chunk.replace("[待继续]", "")

            if "[生成完成]" in next_chunk:
                next_chunk = next_chunk.replace("[生成完成]", "").strip()
                full_content += "\n" + next_chunk
                break

            full_content += "\n" + next_chunk
            context_so_far = full_content[-overlap:] if overlap > 0 else ""

            # 如果段落很短，认为生成完成
            if len(next_chunk) < 200:
                break

        return full_content.strip()

    @retry_llm_call(max_retries=2)
    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        callback=None
    ) -> AsyncGenerator[str, None]:
        """流式生成文本 - 带自动重试机制"""
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))

        async for chunk in self.client.astream(messages):
            content = chunk.content if hasattr(chunk, 'content') else str(chunk)
            if callback:
                await callback(content)
            yield content

    @retry_llm_call(max_retries=3)
    async def generate_with_progress(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        progress_callback=None
    ) -> str:
        """生成文本，支持进度回调

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            progress_callback: 进度回调函数 (callback(content, total_tokens))

        Returns:
            生成的完整文本
        """
        messages = []
        if system_prompt:
            messages.append(("system", system_prompt))
        messages.append(("user", prompt))

        # 使用流式生成，收集完整内容
        full_content = ""
        total_tokens = 0

        async for chunk in self.client.astream(messages):
            content = chunk.content if hasattr(chunk, 'content') else str(chunk)
            full_content += content
            total_tokens += len(content.split())

            # 调用进度回调
            if progress_callback:
                await progress_callback(content, total_tokens)

        return full_content

    @retry_llm_call(max_retries=3)
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None
    ) -> str:
        """多轮对话 - 带自动重试机制"""
        # 转换字典消息为 LangChain 消息对象
        lc_messages = []
        for msg in messages:
            if msg.get("role") == "system":
                lc_messages.append(SystemMessage(content=msg["content"]))
            elif msg.get("role") == "user":
                lc_messages.append(HumanMessage(content=msg["content"]))
            elif msg.get("role") == "assistant":
                lc_messages.append(AIMessage(content=msg["content"]))

        result = await self.client.ainvoke(lc_messages)
        if hasattr(result, 'content'):
            return result.content
        else:
            return str(result)


# 延迟初始化 - 稍后在 main.py 中初始化
llm_client: Optional[LLMService] = None


def init_llm_client(allow_no_key: bool = False, force_reinit: bool = False) -> LLMService:
    """初始化全局 LLM 客户端

    Args:
        allow_no_key: 是否允许在没有 API Key 的情况下初始化
        force_reinit: 是否强制重新初始化（即使已存在实例）
    """
    global llm_client

    # 打印当前环境变量（调试用）
    print(f"[DEBUG] 初始化 LLM 客户端")
    print(f"[DEBUG] OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY', '')[:20]}...")
    print(f"[DEBUG] OPENAI_API_BASE: {os.getenv('OPENAI_API_BASE', '')}")
    print(f"[DEBUG] LLM_MODEL: {os.getenv('LLM_MODEL', '')}")

    if llm_client is None or force_reinit:
        llm_client = LLMService(allow_no_key=allow_no_key)
    return llm_client


# 便捷函数
async def generate_text(prompt: str, system_prompt: str = None) -> str:
    """生成文本的便捷函数"""
    client = init_llm_client()
    return await client.generate(prompt, system_prompt)


async def chat_with_llm(messages: List[Dict[str, str]]) -> str:
    """对话的便捷函数"""
    client = init_llm_client()
    return await client.chat(messages)


async def generate_text_with_progress(
    prompt: str,
    system_prompt: str = None,
    progress_callback=None
) -> str:
    """生成文本并报告进度的便捷函数"""
    client = init_llm_client()
    return await client.generate_with_progress(prompt, system_prompt, progress_callback)


async def generate_text_stream(
    prompt: str,
    system_prompt: str = None,
    callback=None
) -> AsyncGenerator[str, None]:
    """流式生成文本的便捷函数"""
    client = init_llm_client()
    async for chunk in client.generate_stream(prompt, system_prompt, callback):
        yield chunk


async def generate_text_chunked(
    prompt: str,
    system_prompt: str = None,
    chunk_size: int = 2000,
    overlap: int = 100,
    max_chunks: int = 10
) -> str:
    """分段生成长文本的便捷函数
    
    Args:
        prompt: 用户提示词
        system_prompt: 系统提示词
        chunk_size: 每段目标token数
        overlap: 段落重叠长度（保持上下文连续性）
        max_chunks: 最大段数
    
    Returns:
        完整的生成文本
    """
    client = init_llm_client()
    return await client.generate_chunked(prompt, system_prompt, chunk_size, overlap, True, max_chunks)
