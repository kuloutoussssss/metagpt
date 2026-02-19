"""
工程师 Agent v2.0
使用真实的 LLM 生成代码，支持多语言技术栈
"""

from typing import Dict
from .base_agent import BaseAgent
from llm import generate_text
import sys
from pathlib import Path as PathlibPath
sys.path.insert(0, str(PathlibPath(__file__).parent.parent))
from .tech_stack_generators import get_generator


class EngineerV2(BaseAgent):
    """工程师 - 使用真实 LLM 生成代码，支持多语言"""

    def __init__(self, name: str = "王伟"):
        super().__init__(name, "工程师")

    async def work(self, requirement: str, update_callback):
        """执行工程师任务"""
        self.status = "working"
        self.progress = 0.0

        # 任务流程 - 每个任务都调用 LLM，并添加延迟
        import asyncio
        system_prompt = "你是一位资深的 Python 工程师，精通代码开发。"

        # 1. 搭建项目框架
        await self._update_progress(update_callback, "搭建项目框架", 0.15)
        framework_prompt = f"""
作为工程师，请为以下需求设计项目结构：

需求描述：{requirement}

请推荐项目目录结构，说明每个目录的用途。
"""
        await generate_text(framework_prompt, system_prompt)
        await asyncio.sleep(1)

        # 2. 实现数据模型
        await self._update_progress(update_callback, "实现数据模型", 0.3)
        models_prompt = f"""
作为工程师，请为以下需求设计核心数据模型：

需求描述：{requirement}

请列出主要实体及其核心字段，每个实体不超过 5 个字段。
"""
        await generate_text(models_prompt, system_prompt)
        await asyncio.sleep(1)

        # 3. 实现 API 接口
        await self._update_progress(update_callback, "实现 API 接口", 0.5)
        api_prompt = f"""
作为工程师，请为以下需求设计核心 API 接口：

需求描述：{requirement}

请列出主要接口及其功能：
- 接口路径
- HTTP 方法
- 功能说明

每个接口用一行描述。
"""
        await generate_text(api_prompt, system_prompt)
        await asyncio.sleep(1)

        # 4. 实现前端页面
        await self._update_progress(update_callback, "实现前端页面", 0.7)
        ui_prompt = f"""
作为前端工程师，请为以下需求设计页面结构：

需求描述：{requirement}

请列出主要页面及其功能组件，每个页面不超过 100 字。
"""
        await generate_text(ui_prompt, "你是一位资深的前端工程师，精通 UI 设计。")
        await asyncio.sleep(1)

        # 5. 编写单元测试
        await self._update_progress(update_callback, "编写单元测试", 0.85)
        test_prompt = f"""
作为测试工程师，请为以下需求设计测试策略：

需求描述：{requirement}

请列出需要测试的核心功能模块，每个模块说明测试重点。
"""
        await generate_text(test_prompt, "你是一位资深的测试工程师，精通单元测试。")
        await asyncio.sleep(1)

        # 6. 代码审查与优化
        await self._update_progress(update_callback, "代码审查与优化", 1.0)
        review_prompt = f"""
作为代码审查专家，请为以下需求提供代码优化建议：

需求描述：{requirement}

请从以下角度提供优化建议：
- 性能优化
- 安全性
- 可维护性
- 可扩展性

每点不超过 50 字。
"""
        await generate_text(review_prompt, system_prompt)

        await self._mark_completed(update_callback)

    async def generate_sample_code(self, requirement: str, tech_stack: str, project_type: str = "Web应用") -> Dict[str, str]:
        """生成示例代码（使用技术栈生成器）- 支持多语言"""

        print(f"[DEBUG] 开始生成代码 - 技术栈: {tech_stack}, 项目类型: {project_type}")

        # 获取对应技术栈的生成器
        generator = get_generator(tech_stack)
        print(f"[DEBUG] 使用生成器: {generator.__class__.__name__}")

        # 使用生成器生成文件
        files = await generator.generate_files(requirement)

        print(f"[DEBUG] 代码生成完成，共生成 {len(files)} 个文件")

        return files

    async def _get_code_file_queue(self, requirement: str, tech_stack: str, project_type: str = "Web应用") -> list:
        """获取代码文件生成队列（兼容性方法，用于retry_manager）"""
        # 使用技术栈生成器获取文件列表
        generator = get_generator(tech_stack)

        # 调用生成器的文件队列方法（需要从generator中获取）
        # 由于generator.generate_files直接返回生成的文件，我们需要模拟队列
        # 为了兼容retry_manager的逻辑，我们返回一个包装的队列

        # 先实际生成一次文件，然后转换为队列格式
        files = await generator.generate_files(requirement)

        # 将生成的文件转换为队列格式
        # 注意：这里我们无法获取原始的generate_method，所以我们创建一个简单的包装
        file_queue = []
        for filename, content in files.items():
            # 创建一个简单的异步函数来返回内容
            async def _get_content(c=content):
                return c

            file_queue.append((filename, _get_content, ()))

        return file_queue
