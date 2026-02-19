"""
项目经理 Agent v2.0
使用真实的 LLM 生成项目管理文档
"""

from typing import Dict, Any
from .base_agent import BaseAgent
from llm import generate_text
import asyncio


class ProjectManagerV2(BaseAgent):
    """项目经理 - 使用真实 LLM 生成项目计划"""

    def __init__(self, name: str = "刘芳"):
        super().__init__(name, "项目经理")

    async def work(self, requirement: str, update_callback):
        """执行项目经理任务"""
        import asyncio
        self.status = "working"
        self.progress = 0.0

        # 任务流程 - 每个任务都调用 LLM，并添加延迟
        system_prompt = "你是一位资深的项目经理，精通项目管理。"

        # 1. 制定项目计划
        await self._update_progress(update_callback, "制定项目计划", 0.2)
        plan_prompt = f"""
作为项目经理，请为以下需求制定项目计划：

需求描述：{requirement}

请规划：
1. 项目里程碑（至少 3 个）
2. 各阶段时间安排
3. 交付物清单

简洁明了，每个里程碑不超过 100 字。
"""
        await generate_text(plan_prompt, system_prompt)
        await asyncio.sleep(1)

        # 2. 资源评估与分配
        await self._update_progress(update_callback, "资源评估与分配", 0.4)
        resource_prompt = f"""
作为项目经理，请为以下需求评估资源：

需求描述：{requirement}

请评估：
1. 所需人力（角色、人数）
2. 所需时间（各阶段工期）
3. 所需技术资源

每个角色用一句话说明职责。
"""
        await generate_text(resource_prompt, system_prompt)
        await asyncio.sleep(1)

        # 3. 进度跟踪与监控
        await self._update_progress(update_callback, "进度跟踪与监控", 0.6)
        monitor_prompt = f"""
作为项目经理，请为以下需求设计监控方案：

需求描述：{requirement}

请设计：
1. 进度跟踪指标（关键 KPI）
2. 监控频率（日报、周报、月报）
3. 预警机制

每个 KPI 用一句话说明。
"""
        await generate_text(monitor_prompt, system_prompt)
        await asyncio.sleep(1)

        # 4. 风险识别与应对
        await self._update_progress(update_callback, "风险识别与应对", 0.8)
        risk_prompt = f"""
作为项目经理，请为以下需求识别风险：

需求描述：{requirement}

请识别 5 个主要风险：
1. 风险描述
2. 影响等级（高/中/低）
3. 应对策略

每个风险不超过 50 字。
"""
        await generate_text(risk_prompt, system_prompt)
        await asyncio.sleep(1)

        # 5. 完成项目总结
        await self._update_progress(update_callback, "完成项目总结", 1.0)
        await self.generate_project_plan(requirement, "Python")

        await self._mark_completed(update_callback)

    async def generate_project_plan(self, requirement: str, tech_stack: str, project_type: str = "Web应用") -> str:
        """生成项目计划（使用 LLM）"""
        # 根据项目类型调整项目管理重点
        type_specific_focus = {
            "Web应用": """
- 重点关注前端性能优化和用户体验
- 强调 SEO 和响应式设计
- 包含 A/B 测试方案
""",
            "移动应用": """
- 重点关注移动端适配和性能
- 包含应用商店发布流程
- 强调离线功能和弱网体验
""",
            "API服务": """
- 重点关注 API 稳定性和可扩展性
- 强调监控和告警系统
- 包含 SLA 和 QoS 规划
""",
            "数据分析": """
- 重点关注数据质量和处理效率
- 强调数据安全和隐私保护
- 包含数据备份和恢复方案
""",
            "工具软件": """
- 重点关注工具易用性和稳定性
- 强调自动化测试和 CI/CD
- 包含用户培训和支持文档
"""
        }

        type_focus = type_specific_focus.get(project_type, "")

        prompt = f"""
请为以下项目生成完整的项目管理计划：

需求描述：{requirement}
技术栈：{tech_stack}
项目类型：{project_type}
项目周期：30 天

请包含以下内容：
1. 项目概述（项目信息、范围、关键成功因素）
2. 项目团队（团队组成、沟通机制）
3. 项目阶段（详细阶段划分、每个阶段任务、交付物）
4. 时间规划（里程碑计划、甘特图）
5. 资源管理（人力、技术、预算估算）
6. 风险管理（风险识别、应对策略）
7. 质量管理（质量标准、保证措施）
8. 沟通管理（沟通计划、沟通工具）
9. 变更管理（变更流程、控制机制）
10. 项目总结（成功标准、经验教训）
{type_focus}

请使用 Markdown 格式，内容要专业、详细、可执行。
"""

        system_prompt = """你是一位资深的项目经理（PMP 认证），精通项目管理方法论（敏捷、瀑布）。
你输出的项目计划应该专业、详细、可落地，符合企业项目管理标准。"""

        return await generate_text(prompt, system_prompt)

    async def generate_status_report(self, requirement: str) -> str:
        """生成项目状态报告（使用 LLM）"""
        prompt = f"""
请为以下项目生成一份项目状态报告：

需求描述：{requirement}
报告日期：今天
项目状态：进行中
项目周期：30 天

请包含以下内容：
1. 项目概况
2. 进度总结（整体进度、各阶段进度）
3. 任务完成情况（本周任务、下周计划）
4. 资源使用情况（人力投入、技术资源）
5. 风险与问题（当前风险、需要注意的问题）
6. 下一步行动
7. 总结与建议

请使用 Markdown 格式，内容要专业、简洁、有价值。
"""

        system_prompt = """你是一位资深的项目经理，擅长项目状态汇报和干系人沟通。
你输出的状态报告应该专业、简洁、有价值，便于决策者快速了解项目情况。"""

        return await generate_text(prompt, system_prompt)
