"""
产品经理 Agent v2.0
使用真实的 LLM 生成需求文档
"""

from typing import Dict, Any
from .base_agent import BaseAgent
from llm import generate_text
import asyncio
import os
import sys
from pathlib import Path as PathlibPath
sys.path.insert(0, str(PathlibPath(__file__).parent.parent))
from utils.chunked_generation_manager import get_chunked_manager, ChunkedGenerator
from cache import cache_requirement_result, get_cached_requirement_result


class ProductManagerV2(BaseAgent):
    """产品经理 - 使用真实 LLM 生成产品需求"""

    def __init__(self, name: str = "张明"):
        super().__init__(name, "产品经理")

    async def work(self, requirement: str, update_callback):
        """执行产品经理任务"""
        import asyncio
        self.status = "working"
        self.progress = 0.0

        # 使用增强的prompt（包含记忆和经验）
        enhanced_requirement = await self.build_enhanced_prompt(
            base_requirement=requirement,
            include_memories=True,
            include_learnings=True,
            include_shared_context=True
        )

        # 记录需求分析到记忆
        await self.remember(
            memory_type="context",
            key="project_requirement",
            value=requirement[:500],
            importance=8
        )

        system_prompt = "你是一位资深产品经理，擅长需求分析。"

        # 任务流程 - 每个任务都调用 LLM，并添加延迟
        # 1. 分析用户需求
        await self._update_progress(update_callback, "分析用户需求", 0.2)
        analysis_prompt = f"""
作为产品经理，请分析以下用户需求：

需求描述：{enhanced_requirement}

请简要分析：
1. 需求背景和目标
2. 目标用户群体
3. 核心价值主张

请简洁明了，控制在 200 字以内。
"""
        analysis_result = await generate_text(analysis_prompt, system_prompt)

        # 记录分析结果到记忆
        await self.remember(
            memory_type="context",
            key="requirement_analysis",
            value=analysis_result,
            importance=7
        )

        # 记录对话到数据库
        await self.record_conversation(
            turn_id=1,
            role="assistant",
            content=analysis_result,
            tokens=len(analysis_result)
        )

        await asyncio.sleep(1)  # 请求后延迟 1 秒

        # 2. 编写用户故事
        await self._update_progress(update_callback, "编写用户故事", 0.4)
        await self.generate_user_stories(enhanced_requirement)
        await asyncio.sleep(2)  # 长请求后延迟 2 秒

        # 3. 竞品分析
        await self._update_progress(update_callback, "竞品分析", 0.6)
        competitor_prompt = f"""
作为产品经理，请为以下需求进行竞品分析：

需求描述：{enhanced_requirement}

请分析 3-5 个类似的竞品或替代方案，重点关注：
1. 产品定位和特色
2. 优势与不足
3. 可以借鉴的功能

请简洁明了，每个竞品分析不超过 100 字。
"""
        competitor_result = await generate_text(competitor_prompt, system_prompt)

        # 记录对话到数据库
        await self.record_conversation(
            turn_id=2,
            role="assistant",
            content=competitor_result,
            tokens=len(competitor_result)
        )

        await asyncio.sleep(1)

        # 4. 功能优先级排序
        await self._update_progress(update_callback, "功能优先级排序", 0.8)
        priority_prompt = f"""
作为产品经理，请为以下需求的功能进行优先级排序：

需求描述：{enhanced_requirement}

请列出核心功能，并按优先级排序：
- P0：必须有，核心功能
- P1：重要，影响体验
- P2：可选，可延后

每个功能用一句话描述。
"""
        priority_result = await generate_text(priority_prompt, system_prompt)

        # 记录对话到数据库
        await self.record_conversation(
            turn_id=3,
            role="assistant",
            content=priority_result,
            tokens=len(priority_result)
        )

        await asyncio.sleep(1)

        # 5. 完成产品规划文档
        await self._update_progress(update_callback, "完成产品规划文档", 1.0)
        await self.generate_product_requirements(enhanced_requirement)

        await self._mark_completed(update_callback)

    async def generate_user_stories(self, requirement: str) -> str:
        """生成用户故事文档（使用 LLM）- 支持分段生成"""
        # 检查缓存
        cache_key = f"user_stories_{self.current_project_id}"
        cached_result = get_cached_requirement_result(cache_key)
        if cached_result:
            print(f"[缓存] 从缓存加载用户故事文档")
            return cached_result
        
        prompt = f"""
请为以下需求生成详细的用户故事文档：

需求描述：{requirement}

请包含以下内容：
1. 需求分析
2. 用户故事列表（至少 5 个）
3. 每个故事的验收标准
4. 功能优先级排序

请使用 Markdown 格式，语言要专业清晰。

如果文档内容超过2000行，请明确标注'PART 1/3'并暂停，
等待'继续'指令后生成下一部分。
"""

        system_prompt = """你是一位资深产品经理，擅长需求分析和用户故事编写。
你输出的文档应该结构清晰、内容详实、符合产品管理最佳实践。

重要指令：如果内容很长，请在段落末尾标注'[待继续]'，我会要求你继续生成。
如果内容已完整，请在结尾标注'[生成完成]'。"""

        # 使用分段生成管理器
        manager = get_chunked_manager()
        file_id = f"user_stories_{self.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)
        
        # 定义进度回调
        async def progress_callback(chunk_num, total_chunks, content):
            print(f"[进度] 用户故事文档生成进度: {chunk_num}/{total_chunks}")
        
        # 生成分段文本
        result = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=prompt,
            system_prompt=system_prompt,
            max_chunks=5,
            chunk_size=2000,
            progress_callback=progress_callback
        )
        
        # 检查完整性
        if not self._check_document_completeness(result):
            print("[警告] 用户故事文档可能不完整，触发补充生成")
            result = await self._supplement_document(result, prompt, system_prompt)

        # 记录对话到数据库
        await self.record_conversation(
            turn_id=4,
            role="assistant",
            content=f"用户故事文档生成完成，共 {len(result)} 字符",
            tokens=len(result)
        )
        
        # 保存到缓存
        cache_requirement_result(
            requirement=cache_key,
            result=result,
            metadata={
                "type": "user_stories",
                "project_id": self.current_project_id,
                "agent": self.name
            }
        )
        print(f"[缓存] 用户故事文档已保存到缓存")

        return result

    async def generate_product_requirements(self, requirement: str) -> str:
        """生成产品需求文档（使用 LLM）- 支持分段生成"""
        # 检查缓存
        cache_key = f"prd_{self.current_project_id}"
        cached_result = get_cached_requirement_result(cache_key)
        if cached_result:
            print(f"[缓存] 从缓存加载PRD文档")
            
            # 更新共享上下文
            await self.update_shared_context(
                key="user_requirements",
                value=cached_result[:500] + "..."
            )
            
            return cached_result
        
        prompt = f"""
请为以下需求生成完整的产品需求文档（PRD）：

需求描述：{requirement}

请包含以下内容：
1. 项目概述（背景、目标、目标用户）
2. 功能需求（详细的功能列表）
3. 非功能需求（性能、安全、兼容性）
4. 技术约束
5. 项目里程碑

请使用 Markdown 格式，内容要专业、详细、可执行。

如果文档内容超过2000行，请明确标注'PART 1/3'并暂停，
等待'继续'指令后生成下一部分。
"""

        system_prompt = """你是一位资深产品经理，擅长编写 PRD 文档。
你输出的文档应该专业、详细、可执行，符合互联网产品开发标准。

重要指令：如果内容很长，请在段落末尾标注'[待继续]'，我会要求你继续生成。
如果内容已完整，请在结尾标注'[生成完成]'。"""

        # 使用分段生成管理器
        manager = get_chunked_manager()
        file_id = f"prd_{self.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)
        
        # 定义进度回调
        async def progress_callback(chunk_num, total_chunks, content):
            print(f"[进度] PRD文档生成进度: {chunk_num}/{total_chunks}")
        
        # 生成分段文本
        result = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=prompt,
            system_prompt=system_prompt,
            max_chunks=5,
            chunk_size=2000,
            progress_callback=progress_callback
        )

        # 检查完整性
        if not self._check_document_completeness(result):
            print("[警告] PRD文档可能不完整，触发补充生成")
            result = await self._supplement_document(result, prompt, system_prompt)

        # 保存到缓存
        cache_requirement_result(
            requirement=cache_key,
            result=result,
            metadata={
                "type": "prd",
                "project_id": self.current_project_id,
                "agent": self.name
            }
        )
        print(f"[缓存] PRD文档已保存到缓存")

        # 更新共享上下文
        await self.update_shared_context(
            key="user_requirements",
            value=result[:500] + "..."
        )

        return result

    def _check_document_completeness(self, document: str) -> bool:
        """检查文档完整性
        
        Args:
            document: 文档内容
            
        Returns:
            是否完整
        """
        # 检查是否有未完成的标记
        if "[待继续]" in document:
            return False
        
        # 检查文档长度
        if len(document) < 500:  # 文档过短，可能不完整
            return False
        
        # 检查关键部分是否存在（PRD文档）
        required_sections = ["项目概述", "功能需求", "非功能需求", "技术约束"]
        for section in required_sections:
            if section not in document:
                print(f"[警告] 文档缺少关键部分: {section}")
                return False
        
        return True

    async def _supplement_document(self, partial_doc: str, original_prompt: str, system_prompt: str) -> str:
        """补充不完整的文档
        
        Args:
            partial_doc: 部分文档内容
            original_prompt: 原始提示词
            system_prompt: 系统提示词
            
        Returns:
            补充后的完整文档
        """
        supplement_prompt = f"""
以下是一个部分完成的文档：

{partial_doc[-1000:]}

请继续完成这个文档，保持与上面内容的连贯性。
如果内容已完整，请在结尾标注'[生成完成]'。
"""
        
        # 使用分段生成管理器
        manager = get_chunked_manager()
        file_id = f"supplement_{self.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)
        
        # 定义进度回调
        async def progress_callback(chunk_num, total_chunks, content):
            print(f"[进度] 文档补充生成进度: {chunk_num}/{total_chunks}")
        
        # 生成分段文本
        supplement = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=supplement_prompt,
            system_prompt=system_prompt,
            max_chunks=3,
            chunk_size=1500,
            progress_callback=progress_callback
        )
        
        # 合并文档
        return partial_doc + "\n\n" + supplement
