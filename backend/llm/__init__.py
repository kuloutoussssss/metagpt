"""
LLM 模块
集成 OpenAI 兼容的大语言模型
"""

from .llm_service import LLMService, LLMConfig, init_llm_client, llm_client, generate_text, chat_with_llm

__all__ = [
    'LLMService',
    'LLMConfig',
    'init_llm_client',
    'llm_client',
    'generate_text',
    'chat_with_llm',
]
