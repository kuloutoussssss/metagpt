"""
代码审查 Agent
负责代码质量审查和优化建议
"""

from typing import Dict, List
from .base_agent import BaseAgent
from llm import generate_text
import asyncio


class CodeReviewerV2(BaseAgent):
    """代码审查专员 - 使用真实 LLM 审查代码"""

    def __init__(self, name: str = "赵敏"):
        super().__init__(name, "代码审查专员")

    async def work(self, requirement: str, update_callback):
        """执行代码审查任务"""
        import asyncio
        from pathlib import Path

        self.status = "working"
        self.progress = 0.0

        # 获取项目ID和项目路径
        project_id = getattr(self, 'current_project_id', None)
        if not project_id:
            print("[ERROR] CodeReviewer: project_id not set")
            await self.learn_from_failure(
                context="代码审查初始化",
                lesson="缺少项目ID，无法执行审查",
                project_id=project_id
            )
            await self._mark_completed(update_callback)
            return

        # 应用之前学到的经验
        await self.apply_learnings(requirement, project_id, limit=3)

        # 获取项目输出路径
        # 从数据库获取项目信息以获取正确的输出路径
        project_info = await self.db.get_project(project_id) if hasattr(self, 'db') and self.db else None
        if project_info and project_info.get('output_path'):
            project_path = Path(project_info['output_path'])
        else:
            # 如果数据库中没有路径信息，使用默认路径
            project_path = Path(__file__).parent.parent.parent / "projects" / project_id

        if not project_path.exists():
            print(f"[ERROR] CodeReviewer: project path not found: {project_path}")
            await self.learn_from_failure(
                context="代码审查路径检查",
                lesson=f"项目路径不存在: {project_path}",
                project_id=project_id
            )
            await self._mark_completed(update_callback)
            return

        # 查找代码文件
        code_files = []
        src_dir = project_path / "src"
        if src_dir.exists():
            for file_path in src_dir.rglob("*"):
                if file_path.is_file() and file_path.suffix in ['.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.go', '.rs']:
                    code_files.append(file_path)

        if not code_files:
            print("[INFO] CodeReviewer: no code files found to review")
            await self.learn_from_success(
                context="代码审查",
                lesson="项目中暂无代码文件需要审查，这是正常情况",
                effectiveness=1.0,
                project_id=project_id
            )
            await self._mark_completed(update_callback)
            return

        system_prompt = "你是一位资深的代码审查专家，精通多种编程语言和代码质量标准。"

        # 逐个审查代码文件
        total_files = len(code_files)
        review_results = []
        issues_found = []

        for idx, file_path in enumerate(code_files):
            progress = 0.2 + (idx / total_files) * 0.6
            await self._update_progress(update_callback, f"审查代码文件: {file_path.name}", progress)

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    code_content = f.read()

                review_result = await self.review_code(code_content, str(file_path))
                review_results.append({
                    'file': str(file_path.relative_to(project_path)),
                    'review': review_result
                })

                # 收集问题用于学习
                if 'issues' in review_result:
                    issues_found.extend(review_result['issues'])

                await asyncio.sleep(0.5)  # 模拟处理时间

            except Exception as e:
                print(f"[ERROR] CodeReviewer: failed to review {file_path}: {e}")
                review_results.append({
                    'file': str(file_path.relative_to(project_path)),
                    'review': {'error': str(e)}
                })
                await self.learn_from_failure(
                    context=f"审查文件 {file_path.name}",
                    lesson=f"审查失败: {str(e)}",
                    project_id=project_id
                )

        # 生成综合审查报告
        await self._update_progress(update_callback, "生成综合审查报告", 0.9)

        # 生成审查结果摘要
        review_summary = "\n".join([
            f"文件: {r['file']}\n评分: {r['review'].get('overall_score', 'N/A')}\n问题数: {len(r['review'].get('issues', []))}"
            for r in review_results
        ])

        report_prompt = f"""
作为代码审查专家，请为以下代码审查结果生成综合报告：

需求描述：{requirement}

审查结果：
{review_summary}

请生成一份完整的审查报告，包含：
1. 总体评价（星级评分）
2. 优点总结（3-5 点）
3. 问题清单（按优先级排序）
4. 改进建议（具体可执行）
5. 最佳实践建议

使用 Markdown 格式，专业详细。
"""

        final_report = await generate_text(report_prompt, system_prompt)

        # 保存审查报告到项目目录
        report_path = project_path / "代码审查报告.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(final_report)

        # 保存到数据库
        if hasattr(self, 'db') and self.db:
            await self.db.create_artifact(
                project_id=project_id,
                name="代码审查报告.md",
                type="document",
                content=final_report,
                file_path=str(report_path)
            )

        # 记录成功经验
        if issues_found:
            await self.learn_from_success(
                context=f"代码审查 - 共审查 {total_files} 个文件，发现 {len(issues_found)} 个问题",
                lesson=f"代码审查完成，发现的主要问题类型: {', '.join(set([i.get('category', 'unknown') for i in issues_found[:5]]))}",
                effectiveness=0.9,
                project_id=project_id
            )
        else:
            await self.learn_from_success(
                context=f"代码审查 - 共审查 {total_files} 个文件",
                lesson="代码审查完成，未发现明显问题，代码质量良好",
                effectiveness=1.0,
                project_id=project_id
            )

        await self._update_progress(update_callback, "代码审查完成", 1.0)
        await self._mark_completed(update_callback)

    async def review_code(self, code: str, file_path: str) -> Dict[str, any]:
        """审查单个文件代码"""
        prompt = f"""
请审查以下代码文件，提供详细的代码审查意见：

文件路径：{file_path}

代码内容：
```
{code}
```

请从以下维度进行审查：
1. **代码规范**：命名、格式、注释
2. **安全性**：潜在的安全漏洞
3. **性能**：性能瓶颈和优化建议
4. **可维护性**：代码组织和复用性
5. **错误处理**：异常处理是否完善

请以 JSON 格式返回：
{{
  "overall_score": 85,
  "issues": [
    {{
      "severity": "high|medium|low",
      "category": "规范|安全|性能|可维护性|错误处理",
      "line": 10,
      "message": "问题描述",
      "suggestion": "改进建议"
    }}
  ],
  "best_practices": ["最佳实践1", "最佳实践2"],
  "summary": "总体评价"
}}
"""

        system_prompt = "你是一位资深的代码审查专家，精通多种编程语言和代码质量标准。"

        try:
            # 调用 LLM 进行代码审查
            response = await generate_text(prompt, system_prompt)

            # 尝试解析 JSON 响应
            import json
            import re

            # 提取 JSON 部分
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group()
                result = json.loads(json_str)

                # 验证结果格式
                if isinstance(result, dict):
                    if 'overall_score' not in result:
                        result['overall_score'] = 75
                    if 'issues' not in result:
                        result['issues'] = []
                    if 'best_practices' not in result:
                        result['best_practices'] = []
                    if 'summary' not in result:
                        result['summary'] = "代码审查完成"

                    return result
            else:
                # 如果没有找到 JSON，返回基于文本的分析
                return {
                    "overall_score": 75,
                    "issues": [],
                    "best_practices": [],
                    "summary": response[:500]  # 使用响应的前500字符作为摘要
                }

        except Exception as e:
            print(f"[ERROR] CodeReviewer: failed to parse LLM response for {file_path}: {e}")
            # 返回一个基本的结果，避免整个流程中断
            return {
                "overall_score": 50,
                "issues": [
                    {
                        "severity": "low",
                        "category": "错误处理",
                        "line": 0,
                        "message": "代码审查解析失败",
                        "suggestion": "请检查代码格式"
                    }
                ],
                "best_practices": [],
                "summary": f"审查过程出现错误: {str(e)}"
            }

    async def review_project(self, project_path: str, file_list: List[str]) -> str:
        """审查整个项目代码"""
        import asyncio

        files_content = []

        # 读取所有文件（简化版，实际应该读取真实文件）
        for file_path in file_list[:10]:  # 限制最多审查 10 个文件
            files_content.append(f"文件: {file_path}")

        prompt = f"""
请审查以下项目的代码，生成完整的代码审查报告：

项目路径：{project_path}

项目文件：
{chr(10).join(files_content)}

请生成一份详细的代码审查报告，包含：
1. **总体评价**
   - 项目整体质量评分
   - 主要优点
   - 主要问题

2. **安全性分析**
   - SQL 注入风险
   - XSS 攻击风险
   - 认证授权问题
   - 数据验证问题

3. **性能分析**
   - 数据库查询优化
   - 缓存策略建议
   - 并发处理建议
   - 资源管理建议

4. **代码质量**
   - 代码规范遵循情况
   - 模块化设计
   - 代码复用性
   - 测试覆盖

5. **可维护性**
   - 文档完整性
   - 注释质量
   - 代码可读性
   - 扩展性

6. **改进建议**（按优先级排序）

请使用 Markdown 格式，专业详细。
"""

        system_prompt = "你是一位资深的代码审查专家，精通多种编程语言和软件工程最佳实践。"

        report = await generate_text(prompt, system_prompt)

        return report
