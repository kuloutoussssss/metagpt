"""
Agent 工作流共享逻辑
抽取各 Agent 的通用工作流逻辑，避免代码重复
"""

import asyncio
import logging
from typing import Dict, List, Optional, Callable, Any
from abc import ABC, abstractmethod
from datetime import datetime

logger = logging.getLogger(__name__)


class AgentWorkflowStep:
    """工作流步骤"""

    def __init__(
        self,
        name: str,
        progress: float,
        task_func: Callable,
        delay: float = 1.0
    ):
        self.name = name
        self.progress = progress
        self.task_func = task_func
        self.delay = delay


class DocumentGenerationConfig:
    """文档生成配置"""

    def __init__(
        self,
        cache_key: str,
        prompt: str,
        system_prompt: str,
        required_sections: List[str] = None,
        min_length: int = 500
    ):
        self.cache_key = cache_key
        self.prompt = prompt
        self.system_prompt = system_prompt
        self.required_sections = required_sections or []
        self.min_length = min_length


class AgentWorkflow(ABC):
    """Agent 工作流基类，定义通用工作流模式"""

    def __init__(self, agent):
        self.agent = agent

    @abstractmethod
    async def execute(
        self,
        requirement: str,
        update_callback: Callable,
        steps: List[AgentWorkflowStep]
    ) -> None:
        """执行工作流"""
        pass

    async def _execute_step(
        self,
        step: AgentWorkflowStep,
        update_callback: Callable
    ) -> Any:
        """执行单个工作流步骤"""
        await self.agent._update_progress(
            update_callback,
            step.name,
            step.progress
        )

        result = await step.task_func()

        if step.delay > 0:
            await asyncio.sleep(step.delay)

        return result


class StandardAgentWorkflow(AgentWorkflow):
    """标准 Agent 工作流"""

    async def execute(
        self,
        requirement: str,
        update_callback: Callable,
        steps: List[AgentWorkflowStep]
    ) -> None:
        """按顺序执行工作流步骤"""
        for step in steps:
            await self._execute_step(step, update_callback)

        await self.agent._mark_completed(update_callback)


class RetryAgentWorkflow(AgentWorkflow):
    """带重试的 Agent 工作流"""

    def __init__(self, agent, max_retries: int = 3):
        super().__init__(agent)
        self.max_retries = max_retries

    async def execute(
        self,
        requirement: str,
        update_callback: Callable,
        steps: List[AgentWorkflowStep]
    ) -> None:
        """执行工作流，失败时自动重试"""
        for step_idx, step in enumerate(steps):
            retry_count = 0
            last_error = None

            while retry_count < self.max_retries:
                try:
                    result = await self._execute_step(step, update_callback)
                    last_error = None
                    break
                except Exception as e:
                    last_error = e
                    retry_count += 1

                    if retry_count < self.max_retries:
                        logger.warning(
                            f"[{self.agent.name}] 步骤 {step.name} 失败，"
                            f"正在重试 ({retry_count}/{self.max_retries}): {e}"
                        )
                        await asyncio.sleep(2 ** retry_count)  # 指数退避
                    else:
                        logger.error(
                            f"[{self.agent.name}] 步骤 {step.name} 失败，"
                            f"已达到最大重试次数: {e}"
                        )
                        raise

            if last_error:
                raise last_error

        await self.agent._mark_completed(update_callback)


class DocumentGenerationHelper:
    """文档生成辅助类"""

    def __init__(self, agent):
        self.agent = agent

    async def generate_document(
        self,
        config: DocumentGenerationConfig,
        use_chunked: bool = True,
        max_chunks: int = 5,
        chunk_size: int = 2000
    ) -> str:
        """生成文档（支持缓存和分段生成）"""

        # 检查缓存
        from cache import get_cached_requirement_result, cache_requirement_result

        cached_result = get_cached_requirement_result(config.cache_key)
        if cached_result:
            logger.info(f"[缓存] 从缓存加载文档: {config.cache_key}")
            return cached_result

        # 生成分段文本
        result = await self._generate_chunked_text(
            config=config,
            max_chunks=max_chunks,
            chunk_size=chunk_size
        )

        # 检查完整性
        if not self._check_document_completeness(
            result,
            config.required_sections,
            config.min_length
        ):
            logger.warning(f"[警告] 文档可能不完整: {config.cache_key}")
            result = await self._supplement_document(
                result,
                config.prompt,
                config.system_prompt
            )

        # 保存到缓存
        cache_requirement_result(
            requirement=config.cache_key,
            result=result,
            metadata={
                "type": config.cache_key,
                "project_id": self.agent.current_project_id,
                "agent": self.agent.name
            }
        )
        logger.info(f"[缓存] 文档已保存到缓存: {config.cache_key}")

        return result

    async def _generate_chunked_text(
        self,
        config: DocumentGenerationConfig,
        max_chunks: int,
        chunk_size: int
    ) -> str:
        """生成分段文本"""
        from utils.chunked_generation_manager import get_chunked_manager, ChunkedGenerator
        from llm import generate_text

        manager = get_chunked_manager()
        file_id = f"{config.cache_key}_{self.agent.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)

        # 定义进度回调
        async def progress_callback(chunk_num, total_chunks, content):
            logger.info(f"[进度] 文档生成进度: {chunk_num}/{total_chunks} - {config.cache_key}")

        # 生成分段文本
        result = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=config.prompt,
            system_prompt=config.system_prompt,
            max_chunks=max_chunks,
            chunk_size=chunk_size,
            progress_callback=progress_callback
        )

        return result

    def _check_document_completeness(
        self,
        document: str,
        required_sections: List[str],
        min_length: int
    ) -> bool:
        """检查文档完整性"""
        # 检查是否有未完成的标记
        if "[待继续]" in document:
            return False

        # 检查文档长度
        if len(document) < min_length:
            return False

        # 检查关键部分是否存在
        for section in required_sections:
            if section not in document:
                logger.warning(f"[警告] 文档缺少关键部分: {section}")
                return False

        return True

    async def _supplement_document(
        self,
        partial_doc: str,
        original_prompt: str,
        system_prompt: str
    ) -> str:
        """补充不完整的文档"""
        from utils.chunked_generation_manager import get_chunked_manager, ChunkedGenerator
        from llm import generate_text

        supplement_prompt = f"""
以下是一个部分完成的文档：

{partial_doc[-1000:]}

请继续完成这个文档，保持与上面内容的连贯性。
如果内容已完整，请在结尾标注'[生成完成]'。
"""

        manager = get_chunked_manager()
        file_id = f"supplement_{self.agent.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)

        # 生成分段文本
        supplement = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=supplement_prompt,
            system_prompt=system_prompt,
            max_chunks=3,
            chunk_size=1500
        )

        return partial_doc + "\n\n" + supplement


class LearningHelper:
    """学习辅助类"""

    def __init__(self, agent):
        self.agent = agent

    async def apply_learnings_to_context(
        self,
        current_context: str,
        project_id: str = None,
        limit: int = 5
    ) -> str:
        """应用已学经验到当前上下文"""

        learnings = await self.agent.apply_learnings(
            current_context,
            project_id=project_id,
            limit=limit
        )

        if not learnings:
            return current_context

        # 将经验添加到上下文中
        learning_section = "\n\n### 历史经验参考:\n"
        for idx, learning in enumerate(learnings, 1):
            learning_section += f"{idx}. {learning}\n"

        return current_context + learning_section

    async def record_task_completion(
        self,
        task_name: str,
        success: bool,
        details: str,
        project_id: str = None
    ) -> None:
        """记录任务完成情况"""

        if success:
            await self.agent.learn_from_success(
                context=f"完成任务: {task_name}",
                lesson=details,
                effectiveness=0.8,
                project_id=project_id
            )
        else:
            await self.agent.learn_from_failure(
                context=f"任务失败: {task_name}",
                lesson=details,
                project_id=project_id
            )


class ConversationHelper:
    """对话辅助类"""

    def __init__(self, agent):
        self.agent = agent

    async def record_llm_interaction(
        self,
        prompt: str,
        response: str,
        turn_id: int,
        tokens: int = 0,
        project_id: str = None
    ) -> None:
        """记录与LLM的交互"""

        # 记录用户输入
        await self.agent.record_conversation(
            turn_id=turn_id * 2 - 1,
            role="user",
            content=prompt[:500],  # 只记录前500字符
            tokens=len(prompt),
            project_id=project_id
        )

        # 记录助手响应
        await self.agent.record_conversation(
            turn_id=turn_id * 2,
            role="assistant",
            content=response[:500],  # 只记录前500字符
            tokens=tokens or len(response),
            project_id=project_id
        )


class AgentWorkflowManager:
    """Agent 工作流管理器，统一管理所有工作流"""

    def __init__(self, agent):
        self.agent = agent
        self.document_helper = DocumentGenerationHelper(agent)
        self.learning_helper = LearningHelper(agent)
        self.conversation_helper = ConversationHelper(agent)

    async def run_standard_workflow(
        self,
        requirement: str,
        update_callback: Callable,
        steps: List[AgentWorkflowStep]
    ) -> None:
        """运行标准工作流"""
        workflow = StandardAgentWorkflow(self.agent)
        await workflow.execute(requirement, update_callback, steps)

    async def run_retry_workflow(
        self,
        requirement: str,
        update_callback: Callable,
        steps: List[AgentWorkflowStep],
        max_retries: int = 3
    ) -> None:
        """运行带重试的工作流"""
        workflow = RetryAgentWorkflow(self.agent, max_retries)
        await workflow.execute(requirement, update_callback, steps)

    async def generate_llm_response(
        self,
        prompt: str,
        system_prompt: str,
        turn_id: int = 0,
        record_conversation: bool = True,
        delay: float = 1.0
    ) -> str:
        """生成 LLM 响应（包装常用操作）"""
        from llm import generate_text

        response = await generate_text(prompt, system_prompt)

        if record_conversation and turn_id > 0:
            await self.conversation_helper.record_llm_interaction(
                prompt=prompt,
                response=response,
                turn_id=turn_id,
                tokens=len(response)
            )

        if delay > 0:
            await asyncio.sleep(delay)

        return response

    async def generate_document(
        self,
        config: DocumentGenerationConfig,
        update_callback: Optional[Callable] = None,
        step_name: str = "生成文档",
        step_progress: float = 0.5
    ) -> str:
        """生成文档（包装常用操作）"""

        if update_callback:
            await self.agent._update_progress(
                update_callback,
                step_name,
                step_progress
            )

        result = await self.document_helper.generate_document(config)

        return result


def create_llm_step(
    name: str,
    progress: float,
    prompt: str,
    system_prompt: str,
    delay: float = 1.0
) -> AgentWorkflowStep:
    """创建LLM调用步骤"""

    async def llm_task():
        from llm import generate_text
        return await generate_text(prompt, system_prompt)

    return AgentWorkflowStep(
        name=name,
        progress=progress,
        task_func=llm_task,
        delay=delay
    )


def create_document_generation_step(
    name: str,
    progress: float,
    config: DocumentGenerationConfig,
    workflow_manager: AgentWorkflowManager,
    delay: float = 2.0
) -> AgentWorkflowStep:
    """创建文档生成步骤"""

    async def document_task():
        return await workflow_manager.generate_document(config)

    return AgentWorkflowStep(
        name=name,
        progress=progress,
        task_func=document_task,
        delay=delay
    )
