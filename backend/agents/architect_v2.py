"""
架构师 Agent v2.0
使用真实的 LLM 生成架构设计文档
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


class ArchitectV2(BaseAgent):
    """架构师 - 使用真实 LLM 生成系统架构"""

    def __init__(self, name: str = "李华"):
        super().__init__(name, "架构师")

    async def work(self, requirement: str, update_callback):
        """执行架构师任务"""
        import asyncio
        self.status = "working"
        self.progress = 0.0

        # 任务流程 - 每个任务都调用 LLM，并添加延迟
        system_prompt = "你是一位资深系统架构师，精通架构设计。"

        # 1. 分析业务需求
        await self._update_progress(update_callback, "分析业务需求", 0.15)
        analysis_prompt = f"""
作为系统架构师，请从技术角度分析以下需求：

需求描述：{requirement}

请分析：
1. 核心业务流程
2. 技术难点和挑战
3. 系统关键性能指标

请简洁，控制在 200 字以内。
"""
        await generate_text(analysis_prompt, system_prompt)
        await asyncio.sleep(1)

        # 2. 设计系统架构
        await self._update_progress(update_callback, "设计系统架构", 0.3)
        arch_prompt = f"""
作为系统架构师，请为以下需求设计系统架构：

需求描述：{requirement}

请设计分层架构（前端、API、业务层、数据层），说明每一层的职责。
"""
        await generate_text(arch_prompt, system_prompt)
        await asyncio.sleep(1)

        # 3. 技术栈选型
        await self._update_progress(update_callback, "技术栈选型", 0.5)
        tech_prompt = f"""
作为系统架构师，请为以下需求推荐技术栈：

需求描述：{requirement}

推荐：
- 前端框架及理由
- 后端框架及理由
- 数据库类型及理由
- 缓存方案及理由

每个选择用一句话说明理由。
"""
        await generate_text(tech_prompt, system_prompt)
        await asyncio.sleep(1)

        # 4. 设计数据模型
        await self._update_progress(update_callback, "设计数据模型", 0.7)
        data_prompt = f"""
作为系统架构师，请为以下需求设计数据模型：

需求描述：{requirement}

请设计核心实体及其关系：
1. 列出主要实体（如用户、项目、任务等）
2. 每个实体的核心字段
3. 实体之间的关系（1:1, 1:N, N:M）

简洁明了，每个实体不超过 100 字。
"""
        await generate_text(data_prompt, system_prompt)
        await asyncio.sleep(1)

        # 5. API 接口设计
        await self._update_progress(update_callback, "API 接口设计", 0.85)
        await self.generate_api_doc()
        await asyncio.sleep(2)

        # 6. 完成架构文档
        await self._update_progress(update_callback, "完成架构文档", 1.0)
        await self.generate_architecture_doc("Python", requirement)

        await self._mark_completed(update_callback)

    async def generate_architecture_doc(self, tech_stack: str, requirement: str, project_type: str = "Web应用", template_tech_stack: str = None) -> str:
        """生成架构文档（使用 LLM）- 支持分段生成

        Args:
            tech_stack: 用户指定的技术栈
            requirement: 需求描述
            project_type: 项目类型
            template_tech_stack: 模板要求的技术栈（优先级更高）
        """

        # 检查缓存
        cache_key = f"architecture_{self.current_project_id}"
        cached_result = get_cached_requirement_result(cache_key)
        if cached_result:
            print(f"[缓存] 从缓存加载架构文档")
            return cached_result

        # 根据项目类型生成不同的架构提示
        type_specific_requirements = {
            "Web应用": """
- 前后端分离架构设计
- RESTful API 接口设计
- 前端路由和状态管理
- SEO 优化方案
""",
            "移动应用": """
- 移动端 API 设计（考虑弱网环境）
- 离线数据同步方案
- 推送通知架构
- 移动端性能优化方案
""",
            "API服务": """
- API 网关设计
- 服务限流和熔断机制
- API 版本管理策略
- 第三方集成方案
""",
            "数据分析": """
- 数据采集和清洗架构
- 实时数据处理流
- 数据仓库设计
- 数据可视化方案
""",
            "工具软件": """
- 命令行界面设计
- 配置管理方案
- 插件系统架构
- 日志和监控方案
"""
        }

        type_requirements = type_specific_requirements.get(project_type, "")

        # 确定实际使用的技术栈（模板优先）
        actual_tech_stack = template_tech_stack if template_tech_stack else tech_stack

        # 如果使用了模板技术栈，添加强制约束
        tech_stack_constraint = ""
        if template_tech_stack and template_tech_stack != tech_stack:
            tech_stack_constraint = f"""
【重要约束】本项目使用了预定义模板，必须严格遵循模板指定的技术栈：
模板要求技术栈：{template_tech_stack}

请在架构设计中完全使用上述技术栈，不得自行更换！
"""

        prompt = f"""
请为以下项目设计完整的系统架构：

项目需求：{requirement}
用户指定技术栈：{tech_stack}
项目类型：{project_type}
{tech_stack_constraint}

请包含以下内容：
1. 系统总体架构（分层架构图）
2. 技术栈详细说明（前端、后端、数据库、中间件）
3. 数据模型设计（核心实体、表结构、索引）
4. 系统安全设计（认证授权、数据安全、传输安全）
5. 性能优化方案（数据库优化、缓存策略、前端优化）
6. 部署架构（生产环境架构图）
{type_requirements}

请使用 Markdown 格式，内容要专业、详细、可落地。
"""

        system_prompt = f"""你是一位资深系统架构师，精通多种技术栈和架构模式。
你输出的架构文档应该专业、详细、可落地，符合企业级项目标准。

{tech_stack_constraint}

重要指令：如果内容很长，请在段落末尾标注'[待继续]'，我会要求你继续生成。
如果内容已完整，请在结尾标注'[生成完成]'。"""

        # 使用分段生成管理器
        manager = get_chunked_manager()
        file_id = f"architecture_{self.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)

        # 定义进度回调
        async def progress_callback(chunk_num, total_chunks, content):
            print(f"[进度] 架构文档生成进度: {chunk_num}/{total_chunks}")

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
            print("[警告] 架构文档可能不完整，触发补充生成")
            result = await self._supplement_document(result, prompt, system_prompt)

        # 保存到缓存
        cache_requirement_result(
            requirement=cache_key,
            result=result,
            metadata={
                "type": "architecture",
                "project_id": self.current_project_id,
                "agent": self.name
            }
        )
        print(f"[缓存] 架构文档已保存到缓存")

        return result

    def _check_document_completeness(self, document: str) -> bool:
        """检查架构文档完整性"""
        # 检查是否有未完成的标记
        if "[待继续]" in document:
            return False

        # 检查文档长度
        if len(document) < 500:
            return False

        # 检查关键部分是否存在
        required_sections = ["系统总体架构", "技术栈", "数据模型", "安全设计"]
        for section in required_sections:
            if section not in document:
                print(f"[警告] 架构文档缺少关键部分: {section}")
                return False

        return True

    async def _supplement_document(self, partial_doc: str, original_prompt: str, system_prompt: str) -> str:
        """补充不完整的架构文档"""
        supplement_prompt = f"""
以下是一个部分完成的架构文档：

{partial_doc[-1000:]}

请继续完成这个架构文档，保持与上面内容的连贯性。
如果内容已完整，请在结尾标注'[生成完成]'。
"""

        manager = get_chunked_manager()
        file_id = f"architecture_supplement_{self.current_project_id}"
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

    async def generate_api_doc(self) -> str:
        """生成 API 文档（使用 LLM）- 支持分段生成"""

        # 检查缓存
        cache_key = f"api_doc_{self.current_project_id}"
        cached_result = get_cached_requirement_result(cache_key)
        if cached_result:
            print(f"[缓存] 从缓存加载API文档")
            return cached_result

        prompt = """
请生成一份完整的 RESTful API 接口文档，针对一个通用的项目管理系统。

请包含以下内容：
1. API 基础信息（Base URL、认证方式、响应格式）
2. 认证接口（注册、登录、刷新 Token）
3. 用户管理接口（CRUD 操作）
4. 项目管理接口（CRUD 操作）
5. 任务管理接口（CRUD 操作）
6. 错误码说明
7. 分页参数说明
8. 速率限制说明

请使用 Markdown 格式，示例要完整、规范。
"""

        system_prompt = """你是一位资深的 API 设计师，精通 RESTful API 设计规范。
你输出的 API 文档应该规范、完整、易于理解。

重要指令：如果内容很长，请在段落末尾标注'[待继续]'，我会要求你继续生成。
如果内容已完整，请在结尾标注'[生成完成]'。"""

        # 使用分段生成管理器
        manager = get_chunked_manager()
        file_id = f"api_doc_{self.current_project_id}"
        generator = ChunkedGenerator(manager, file_id)

        # 生成分段文本
        result = await generator.generate_chunked_text(
            generate_func=generate_text,
            prompt=prompt,
            system_prompt=system_prompt,
            max_chunks=3,
            chunk_size=1500
        )

        # 检查完整性
        if "[待继续]" in result or len(result) < 500:
            print("[警告] API文档可能不完整，触发补充生成")
            result = await self._supplement_document(result, prompt, system_prompt)

        # 保存到缓存
        cache_requirement_result(
            requirement=cache_key,
            result=result,
            metadata={
                "type": "api_doc",
                "project_id": self.current_project_id,
                "agent": self.name
            }
        )
        print(f"[缓存] API文档已保存到缓存")

        return result
