"""
重试执行管理器
处理任务重试后的自动执行逻辑
"""
import asyncio
import os
import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from agents import (
    ProductManagerV2,
    ArchitectV2,
    EngineerV2,
    ProjectManagerV2,
    CodeReviewerV2
)

# 创建全局线程池执行器
_executor = None

# 防止重复执行的项目ID集合
_executing_projects = set()

def clear_executing_flag(project_id: str):
    """清除项目执行标记

    Args:
        project_id: 项目ID
    """
    global _executing_projects
    if project_id in _executing_projects:
        _executing_projects.remove(project_id)
        print(f"[DEBUG] 项目 {project_id} 执行标记已清除")

def is_project_executing(project_id: str) -> bool:
    """检查项目是否正在执行

    Args:
        project_id: 项目ID

    Returns:
        bool: 是否正在执行
    """
    global _executing_projects
    return project_id in _executing_projects

def get_executor() -> ThreadPoolExecutor:
    """获取全局线程池执行器"""
    global _executor
    if _executor is None:
        _executor = ThreadPoolExecutor(max_workers=4)
    return _executor

def run_in_executor(func, *args):
    """在线程池中执行同步函数"""
    loop = asyncio.get_event_loop()
    return loop.run_in_executor(get_executor(), func, *args)


async def check_file_completeness_async(file_path: str, file_type: str = "code") -> tuple[bool, str]:
    """异步检查文件完整性（优化版：在线程池中执行）

    Args:
        file_path: 文件路径
        file_type: 文件类型 (code, md, json等)

    Returns:
        (是否完整, 不完整原因)
    """
    return await run_in_executor(check_file_completeness, file_path, file_type)


def check_file_completeness(file_path: str, file_type: str = "code") -> tuple[bool, str]:
    """检查文件完整性（优化版：添加抽样检查）

    Args:
        file_path: 文件路径
        file_type: 文件类型 (code, md, json等)

    Returns:
        (是否完整, 不完整原因)
    """
    if not os.path.exists(file_path):
        return False, "文件不存在"

    # 获取文件大小
    file_size = os.path.getsize(file_path)
    
    # 读取文件内容（对于大文件只读取前10KB）
    max_read_size = 10 * 1024  # 10KB
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        if file_size > max_read_size:
            content = f.read(max_read_size)
        else:
            content = f.read()

    # 检查文件长度
    if len(content) < 100 and file_type != 'md':
        return False, "文件内容过短"

    # 检查是否有未完成的标记
    incomplete_markers = ["[待继续]", "[待完成]", "[继续生成]", "[CONTINUE]", "[TODO]", "[待补充]"]
    for marker in incomplete_markers:
        if marker in content:
            return False, f"包含未完成标记: {marker}"

    # 对于Markdown文档，检查关键部分
    if file_type == "md":
        if len(content) < 500:
            return False, "Markdown文档内容过短"
        # 检查是否以正常标题或段落结尾
        lines = content.strip().split('\n')
        last_line = lines[-1].strip()
        if last_line.endswith('...') or last_line.endswith('……'):
            return False, "文档以省略号结尾"

    # 对于Python文件，检查语法完整性
    if file_type == "py":
        # 检查是否有未闭合的括号、引号等
        open_braces = content.count('(') + content.count('[') + content.count('{')
        close_braces = content.count(')') + content.count(']') + content.count('}')
        if open_braces != close_braces:
            return False, "括号不匹配，可能不完整"

        # 检查是否有多行字符串未闭合
        triple_quotes = content.count('"""') + content.count("'''")
        if triple_quotes % 2 != 0:
            return False, "多行字符串未闭合"

    # 对于JSON文件，尝试解析
    if file_type == "json":
        try:
            import json
            json.loads(content)
        except json.JSONDecodeError as e:
            return False, f"JSON解析失败: {str(e)}"

    return True, ""


async def check_project_completeness(project_id: str, project_path: str, manager, db) -> Dict[str, Any]:
    """检查项目文件的完整性（优化版）

    Args:
        project_id: 项目ID
        project_path: 项目路径
        manager: WebSocket连接管理器
        db: 数据库实例

    Returns:
        检查结果字典
    """
    incomplete_files = []

    # 定义需要检查的文件（根据实际生成的文件调整）
    required_files = {
        "产品需求文档.md": ("md", ["项目概述", "功能需求"]),
        "技术架构.md": ("md", ["系统总体架构", "技术栈"]),
        "用户故事.md": ("md", ["用户故事", "验收标准"]),
        "src/main.py": ("py", []),
        "src/models.py": ("py", []),
        "src/utils.py": ("py", []),
        "API文档.md": ("md", []),
        "项目计划.md": ("md", [])
    }

    for filename, (file_type, required_sections) in required_files.items():
        file_path = os.path.join(project_path, filename)

        is_complete, reason = check_file_completeness(file_path, file_type)

        if not is_complete:
            incomplete_files.append({
                "filename": filename,
                "reason": reason,
                "file_type": file_type
            })

            # 记录到数据库（批量记录）
            await db.create_log(
                project_id=project_id,
                level="warning",
                message=f"文件不完整: {filename} - {reason}"
            )

    # 批量广播警告，而不是逐个广播
    if incomplete_files:
        incomplete_filenames = [f["filename"] for f in incomplete_files]
        await manager.broadcast({
            "type": "warning",
            "message": f"⚠️ 发现 {len(incomplete_files)} 个文件可能不完整: {', '.join(incomplete_filenames)}"
        })

    result = {
        "project_id": project_id,
        "is_complete": len(incomplete_files) == 0,
        "incomplete_files": incomplete_files,
        "total_files": len(required_files),
        "complete_files": len(required_files) - len(incomplete_files)
    }

    # 记录检查结果到数据库
    await db.create_log(
        project_id=project_id,
        level="info",
        message=f"项目完整性检查: {result['complete_files']}/{result['total_files']} 个文件完整"
    )

    return result


async def resume_project_execution(project_id: str, projects: Dict, db, manager, DEFAULT_OUTPUT_DIR: str):
    """恢复项目执行（后台任务）

    Args:
        project_id: 项目ID
        projects: 内存中的项目字典
        db: 数据库实例
        manager: WebSocket 连接管理器
        DEFAULT_OUTPUT_DIR: 默认输出目录
    """
    global _executing_projects

    # 检查是否正在执行，防止重复执行
    if project_id in _executing_projects:
        print(f"[WARN] 项目 {project_id} 正在执行中，跳过重复执行")
        return

    # 标记为正在执行
    _executing_projects.add(project_id)

    try:
        # 确保使用正确的 LLM 配置
        print(f"[DEBUG] 当前环境变量 OPENAI_API_BASE: {os.getenv('OPENAI_API_BASE')}")
        print(f"[DEBUG] 当前环境变量 LLM_MODEL: {os.getenv('LLM_MODEL')}")

        # 重新初始化全局 LLM 客户端以获取最新配置
        # 注意：不直接从 main 导入，避免循环导入
        from llm import init_llm_client
        llm_client = init_llm_client(allow_no_key=True)

        # 传递 LLM 客户端给 Agent 使用
        # LLM 客户端已在调用方（websocket/connection.py）中更新

        # 获取项目信息
        project_info = await db.get_project(project_id)
        if not project_info:
            print(f"项目 {project_id} 不存在")
            return

        # 获取项目的任务
        tasks = await db.list_tasks(project_id)
        if not tasks:
            print(f"项目 {project_id} 没有待执行的任务")
            return

        print(f"[DEBUG] 开始恢复项目 {project_id} 的执行，待处理任务数: {len(pending_tasks)}")

        # 检查项目是否在内存中
        from routes.models import ProjectStatus, AgentStatus

        if project_id not in projects:
            # 重新加载项目到内存
            projects[project_id] = ProjectStatus(
                project_id=project_id,
                requirement=project_info["requirement"],
                tech_stack=project_info["tech_stack"],
                project_type=project_info.get("project_type", "Web应用"),
                status="processing",
                agents=[],
                artifacts={},
                created_at=project_info["created_at"],
                output_path=project_info["output_path"],
                output_dir=DEFAULT_OUTPUT_DIR
            )
            # 保存模板ID
            projects[project_id].template_id = project_info.get("template_id")

        projects[project_id].status = "processing"

        # 创建对应的 Agent
        agent_classes = {
            "产品经理": ProductManagerV2,
            "架构师": ArchitectV2,
            "工程师": EngineerV2,
            "项目经理": ProjectManagerV2,
            "代码审查专员": CodeReviewerV2
        }

        # 更新内存中的 agents 状态
        projects[project_id].agents = []
        for task in pending_tasks:
            agent_class = agent_classes.get(task["agent_role"])
            if agent_class:
                progress = task.get("progress", 0.0)
                if progress is None or progress == 'None':
                    progress = 0.0
                try:
                    progress = float(progress)
                except (ValueError, TypeError):
                    progress = 0.0
                projects[project_id].agents.append(
                    AgentStatus(
                        name=task["agent_name"],
                        role=task["agent_role"],
                        status=task["status"],
                        progress=progress,
                        current_task=task.get("current_task")
                    )
                )

        # 广播项目启动消息
        await manager.broadcast({
            "type": "project_started",
            "project_id": project_id,
            "agents": [{"name": t["agent_name"], "role": t["agent_role"]} for t in pending_tasks]
        })

        async def update_callback(message):
            """更新回调函数"""
            await manager.broadcast({
                "project_id": project_id,
                **message
            })

            if message.get("type") in ["info", "error"]:
                msg_text = message.get("message", "")
                if msg_text:  # 只记录非空消息
                    await db.create_log(
                        project_id=project_id,
                        level="info",
                        message=msg_text
                    )
            # agent_update 消息不记录到日志

        # 执行待处理的任务
        for task in pending_tasks:
            agent_class = agent_classes.get(task["agent_role"])
            if not agent_class:
                continue

            print(f"[DEBUG] 开始执行任务: {task['agent_name']} ({task['agent_role']})")

            # 更新任务状态为进行中
            await db.update_task_status(
                task_id=task["id"],
                status="working",
                current_task=task["current_task"] or "开始执行",
                progress=0.0
            )

            # 广播初始状态
            await manager.broadcast({
                "type": "agent_update",
                "project_id": project_id,
                "agent_name": task["agent_name"],
                "agent_role": task["agent_role"],
                "status": "working",
                "current_task": task["current_task"] or "开始执行",
                "progress": 0.0
            })

            # 创建并执行 Agent（带错误捕获）
            agent = agent_class(task["agent_name"])

            # 设置 Agent 的数据库连接和项目 ID
            agent.set_database(db)
            agent.set_project_id(project_id)

            # 设置会议持久化回调
            from agents.meeting_manager import get_meeting_manager
            meeting_manager = get_meeting_manager()

            async def meeting_persistence_callback(meeting_data):
                if meeting_data and meeting_data.get("meeting_id"):
                    try:
                        db.create_meeting(
                            project_id=project_id,
                            meeting_id=meeting_data.get("meeting_id"),
                            topic=meeting_data.get("topic"),
                            status=meeting_data.get("status"),
                            participants=meeting_data.get("participants", []),
                            decisions=meeting_data.get("decisions", []),
                            summary=" | ".join(meeting_data.get("notes", []))
                        )
                        print(f"[DEBUG] 会议记录已保存: {meeting_data.get('meeting_id')}")
                    except Exception as e:
                        print(f"[ERROR] 保存会议记录失败: {e}")

            meeting_manager.set_persistence_callback(meeting_persistence_callback)

            # 初始化自动化会议系统（单例模式）
            from agents.automated_meeting import AutomatedMeetingManager
            from agents.meeting_trigger import MeetingTrigger

            # 创建agents_dict
            agents_dict_for_meeting = {}
            for ag in projects[project_id].agents:
                agents_dict_for_meeting[ag.name] = None  # Agent实例稍后填充

            # 使用单例模式，防止重复创建
            automated_meeting = AutomatedMeetingManager(agents_dict_for_meeting, project_id)
            meeting_trigger = MeetingTrigger(automated_meeting)

            # 自动化会议持久化回调（统一处理到数据库日志）
            async def automated_meeting_persistence_callback(meeting_data):
                meeting_type_str = meeting_data.get("meeting_type")
                if meeting_type_str == "standup":
                    # 保存站会简报
                    await db.create_log(
                        project_id=project_id,
                        level="info",
                        message=f"每日站会简报: {meeting_data.get('briefing', '')}"
                    )
                elif meeting_type_str == "review":
                    # 保存评审结果
                    review_result = meeting_data.get("review_result", {})
                    passed = review_result.get('passed', False)
                    await db.create_log(
                        project_id=project_id,
                        level="info",
                        message=f"评审结果: {'通过' if passed else '未通过'}"
                    )
                elif meeting_type_str == "retrospective":
                    # 保存复盘报告
                    report = meeting_data.get("report", {})
                    await db.create_log(
                        project_id=project_id,
                        level="info",
                        message=f"复盘报告: {len(report.get('bottlenecks', []))}个瓶颈"
                    )

            # 注意：不设置单独的persistence_callback，已在_hold_phase_meeting中设置统一的回调

            # 启动每日站会调度
            meeting_trigger.start_daily_standup_scheduler()

            # 注册事件处理器（在Agent执行时会触发）
            meeting_trigger.register_event_handler("architecture_complete", lambda mid: None)
            meeting_trigger.register_event_handler("code_complete", lambda mid: None)
            meeting_trigger.register_event_handler("version_release", lambda mid: None)
            meeting_trigger.register_event_handler("iteration_complete", lambda mid: None)

            print(f"[AutomatedMeeting] 自动化会议系统已初始化")

            try:
                await agent.work(project_info["requirement"], update_callback)
                # 执行成功，清除错误信息
                error_message = None
            except Exception as e:
                # 执行失败，记录错误
                error_message = str(e)
                print(f"[ERROR] Agent {task['agent_name']} 执行失败: {error_message}")
                import traceback
                traceback.print_exc()

                # 记录到数据库
                await db.create_log(
                    project_id=project_id,
                    level="error",
                    message=f"Agent {task['agent_name']} 执行失败: {error_message}"
                )

            # 保存 Agent 的记忆到数据库
            try:
                await agent.save_memories(project_id)
                print(f"[DEBUG] 已保存 Agent {task['agent_name']} 的记忆")
            except Exception as e:
                print(f"[ERROR] 保存 Agent {task['agent_name']} 记忆失败: {e}")

            # 更新任务状态
            await db.update_task_status(
                task_id=task["id"],
                status=agent.status,
                current_task=agent.current_task,
                progress=agent.progress,
                error_message=error_message
            )

            # 更新内存中的 agent 状态
            for ag in projects[project_id].agents:
                if ag.name == task["agent_name"]:
                    ag.status = agent.status
                    ag.current_task = agent.current_task
                    ag.progress = agent.progress
                    break

            print(f"[DEBUG] 任务完成: {task['agent_name']}, 状态: {agent.status}")

            # Agent 完成后召开阶段会议（在关键节点）
            if agent.status == "completed":
                await _hold_phase_meeting(
                    task=task,
                    project_id=project_id,
                    agents=projects[project_id].agents,
                    manager=manager,
                    db=db
                )

        # 检查是否所有任务都完成了
        all_tasks = await db.list_tasks(project_id)
        if all(t["status"] == "completed" for t in all_tasks):
            print(f"[DEBUG] 项目 {project_id} 所有任务已完成，开始生成文档")

            # 全局 LLM 客户端已在函数开始时更新，无需重复更新
            print("[DEBUG] 使用已更新的全局 LLM 客户端生成文档")

            # 生成项目文档
            await generate_project_artifacts(project_id, projects, db, manager, DEFAULT_OUTPUT_DIR)

            # 更新项目状态为完成
            projects[project_id].status = "completed"
            await db.update_project_status(project_id, "completed", progress=1.0)
            
            # 立即清理执行标记，确保不会重复执行
            if project_id in _executing_projects:
                _executing_projects.remove(project_id)
                print(f"[DEBUG] 项目 {project_id} 已清理执行标记")

            # 获取生成的文件列表
            artifacts = []
            project_dir = Path(projects[project_id].output_path)
            if project_dir.exists():
                for file_path in project_dir.rglob("*"):
                    if file_path.is_file():
                        artifacts.append(str(file_path.relative_to(project_dir)))

            # 进行完整性检查
            print(f"[DEBUG] 项目完成，开始完整性检查")
            await manager.broadcast({
                "type": "info",
                "message": "🔍 开始检查项目文件完整性..."
            })

            completeness_result = await check_project_completeness(
                project_id=project_id,
                project_path=projects[project_id].output_path,
                manager=manager,
                db=db
            )

            if completeness_result["is_complete"]:
                await manager.broadcast({
                    "type": "info",
                    "message": f"✅ 项目文件完整性检查通过 ({completeness_result['complete_files']}/{completeness_result['total_files']} 个文件)"
                })
            else:
                await manager.broadcast({
                    "type": "warning",
                    "message": f"⚠️ 项目文件完整性检查完成，发现 {len(completeness_result['incomplete_files'])} 个文件可能不完整"
                })

            await manager.broadcast({
                "type": "project_completed",
                "project_id": project_id,
                "output_path": projects[project_id].output_path,
                "artifacts": artifacts
            })

            print(f"[DEBUG] 项目 {project_id} 恢复执行完成")

    except Exception as e:
        print(f"恢复项目执行失败: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # 移除执行标记
        if project_id in _executing_projects:
            _executing_projects.remove(project_id)


async def generate_project_artifacts(project_id: str, projects: Dict, db, manager, DEFAULT_OUTPUT_DIR: str, skip_existing: bool = False):
    """生成项目文档（逐个生成并实时保存，支持断点续传）

    Args:
        project_id: 项目ID
        projects: 内存中的项目字典
        db: 数据库实例
        manager: WebSocket 连接管理器
        DEFAULT_OUTPUT_DIR: 默认输出目录
        skip_existing: 是否跳过已存在的文件（断点续传）
    """
    artifacts = {}
    errors = {}
    saved_files = []

    try:
        project = projects[project_id]
        output_dir = getattr(project, 'output_dir', DEFAULT_OUTPUT_DIR)
        project_dir = Path(output_dir) / project_id
        project_dir.mkdir(parents=True, exist_ok=True)

        pm = ProductManagerV2("张明")
        arch = ArchitectV2("李华")
        eng = EngineerV2("王伟")
        reviewer = CodeReviewerV2("赵敏")
        proj_mgr = ProjectManagerV2("刘芳")

        # 为所有Agent设置数据库连接
        for agent in [pm, arch, eng, reviewer, proj_mgr]:
            agent.set_database(db)
            agent.set_project_id(project_id)

        await manager.broadcast({
            "type": "info",
            "message": "📝 正在生成项目文档..."
        })

        # 获取项目使用的模板信息
        template_tech_stack = None
        if hasattr(project, 'template_id') and project.template_id:
            from templates import get_template_library
            template_library = get_template_library()
            template = template_library.get_template(project.template_id)
            if template:
                template_tech_stack = template.tech_stack
                print(f"[DEBUG] 项目使用模板: {project.template_id}, 模板技术栈: {template_tech_stack}")

        # 逐个生成并保存文档，失败时继续生成其他文档（断点续传）
        doc_queue = [
            ("用户故事.md", pm.generate_user_stories, (project.requirement,), "document"),
            ("产品需求文档.md", pm.generate_product_requirements, (project.requirement,), "document"),
            ("技术架构.md", arch.generate_architecture_doc, (project.tech_stack, project.requirement, project.project_type, template_tech_stack), "document"),
            ("API文档.md", arch.generate_api_doc, (), "document"),
            ("代码审查报告.md", reviewer.review_project, (str(project_dir), ["README.md"]), "document"),
            ("项目计划.md", proj_mgr.generate_project_plan, (project.requirement, project.tech_stack), "document"),
            ("项目状态报告.md", proj_mgr.generate_status_report, (project.requirement,), "document"),
        ]

        # 逐个生成并保存文档文件
        for i, (filename, generate_method, args, file_type) in enumerate(doc_queue, 1):
            # 检查是否跳过已存在的文件
            if skip_existing:
                existing_artifact = await db.get_artifact_by_name(project_id, filename)
                if existing_artifact and (project_dir / filename).exists():
                    print(f"[DEBUG] 跳过已存在: {filename}")
                    await manager.broadcast({
                        "type": "info",
                        "message": f"⏭️  跳过已存在: {filename}"
                    })
                    saved_files.append(filename)
                    artifacts[filename] = existing_artifact.get("content", "")
                    continue

            try:
                # 广播开始生成消息
                await manager.broadcast({
                    "type": "info",
                    "message": f"🔄 正在生成文档 ({i}/{len(doc_queue)}): {filename}"
                })

                # 逐个生成文档
                content = await generate_method(*args)
                artifacts[filename] = content

                # 立即保存到磁盘
                file_path = project_dir / filename
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                # 立即保存到数据库
                await db.create_artifact(
                    project_id=project_id,
                    name=filename,
                    type=file_type,
                    content=content,
                    file_path=str(file_path)
                )

                # 保存到缓存
                from cache import cache_requirement_result
                cache_key = f"{project_id}_{file_type}_{filename}"
                cache_requirement_result(
                    requirement=cache_key,
                    result=content,
                    metadata={
                        "type": file_type,
                        "project_id": project_id,
                        "file": filename,
                        "requirement": project.requirement
                    }
                )
                print(f"[DEBUG] 已保存缓存: {cache_key}")

                # 记录审计日志
                await db.create_audit_log(
                    user_id=None,
                    action="generate_artifact",
                    resource_type="artifact",
                    resource_id=filename,
                    details=json.dumps({
                        "project_id": project_id,
                        "file_type": file_type,
                        "file_name": filename
                    }),
                    status="success"
                )

                saved_files.append(filename)
                print(f"[DEBUG] 成功生成并保存文档 ({i}/{len(doc_queue)}): {filename}")
                await manager.broadcast({
                    "type": "info",
                    "message": f"✅ 已生成并保存: {filename}"
                })
            except Exception as e:
                errors[filename] = str(e)
                print(f"[ERROR] 生成/保存 {filename} 失败: {e}")
                await manager.broadcast({
                    "type": "error",
                    "message": f"❌ 生成/保存 {filename} 失败: {str(e)}"
                })

        # 生成代码文件 - 逐一生成、逐个保存，使用 engineer_v2.py 的 generate_sample_code 方法
        try:
            await manager.broadcast({
                "type": "info",
                "message": "📝 开始生成代码文件..."
            })

            code_dir = project_dir / "src"
            code_dir.mkdir(exist_ok=True)

            # 获取代码文件列表（不立即生成，而是逐个调用）
            code_file_queue = await eng._get_code_file_queue(
                project.requirement,
                project.tech_stack,
                project.project_type if hasattr(project, 'project_type') else "Web应用"
            )

            code_files = {}  # 存储生成的代码内容，用于后续代码审查
            generated_code_filenames = []

            for i, (filename, generate_method, args) in enumerate(code_file_queue, 1):
                try:
                    # 检查是否跳过已存在的代码文件
                    if skip_existing:
                        existing_artifact = await db.get_artifact_by_name(project_id, filename)
                        if existing_artifact and (code_dir / filename).exists():
                            print(f"[DEBUG] 跳过已存在代码: {filename}")
                            saved_files.append(filename)
                            generated_code_filenames.append(filename)
                            # 从数据库加载已存在的内容
                            code_files[filename] = existing_artifact.get("content", "")
                            continue

                    # 广播开始生成消息
                    await manager.broadcast({
                        "type": "info",
                        "message": f"🔄 正在生成代码文件 ({i}/{len(code_file_queue)}): {filename}"
                    })

                    # 逐个生成代码文件
                    code_content = await generate_method(*args)
                    code_files[filename] = code_content

                    # 立即保存到磁盘
                    code_file_path = code_dir / filename
                    # 确保父目录存在
                    code_file_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(code_file_path, 'w', encoding='utf-8') as f:
                        f.write(code_content)

                    # 立即保存到数据库
                    await db.create_artifact(
                        project_id=project_id,
                        name=filename,
                        type="code",
                        content=code_content,
                        file_path=str(code_file_path)
                    )

                    # 保存到缓存
                    from cache import cache_requirement_result
                    cache_key = f"{project_id}_code_{filename}"
                    cache_requirement_result(
                        requirement=cache_key,
                        result=code_content,
                        metadata={
                            "type": "code",
                            "project_id": project_id,
                            "file": filename,
                            "requirement": project.requirement
                        }
                    )
                    print(f"[DEBUG] 已保存代码缓存: {cache_key}")

                    # 记录审计日志
                    await db.create_audit_log(
                        user_id=None,
                        action="generate_code",
                        resource_type="code",
                        resource_id=filename,
                        details=json.dumps({
                            "project_id": project_id,
                            "file_name": filename
                        }),
                        status="success"
                    )

                    generated_code_filenames.append(filename)
                    saved_files.append(filename)
                    print(f"[DEBUG] 成功生成并保存代码 ({i}/{len(code_file_queue)}): {filename}")

                    # 广播完成消息
                    await manager.broadcast({
                        "type": "info",
                        "message": f"✅ 已生成并保存: {filename}"
                    })

                except Exception as e:
                    errors[filename] = str(e)
                    print(f"[ERROR] 生成/保存代码 {filename} 失败: {e}")
                    await manager.broadcast({
                        "type": "error",
                        "message": f"❌ 生成/保存 {filename} 失败: {str(e)}"
                    })

            artifacts["项目代码"] = code_files
            print(f"[DEBUG] 成功生成并保存 {len(generated_code_filenames)} 个代码文件")
            await manager.broadcast({
                "type": "info",
                "message": f"✅ 已完成 {len(generated_code_filenames)} 个代码文件的生成"
            })

            # 代码审查 - 所有代码文件生成完成后进行审查
            if generated_code_filenames:
                try:
                    await manager.broadcast({
                        "type": "info",
                        "message": "🔍 开始代码审查..."
                    })

                    review_report = await reviewer.review_project(
                        project_path=str(project_dir),
                        file_list=generated_code_filenames
                    )

                    # 保存代码审查报告
                    review_filename = "代码审查报告.md"
                    review_file_path = project_dir / review_filename
                    with open(review_file_path, 'w', encoding='utf-8') as f:
                        f.write(review_report)

                    # 保存到数据库
                    await db.create_artifact(
                        project_id=project_id,
                        name=review_filename,
                        type="document",
                        content=review_report,
                        file_path=str(review_file_path)
                    )

                    saved_files.append(review_filename)
                    artifacts[review_filename] = review_report
                    print(f"[DEBUG] 成功生成并保存: {review_filename}")
                    await manager.broadcast({
                        "type": "info",
                        "message": f"✅ 已生成并保存: {review_filename}"
                    })
                except Exception as e:
                    errors[review_filename] = str(e)
                    print(f"[ERROR] 代码审查失败: {e}")
                    await manager.broadcast({
                        "type": "error",
                        "message": f"❌ 代码审查失败: {str(e)}"
                    })
        except Exception as e:
            errors["项目代码"] = str(e)
            print(f"[ERROR] 生成项目代码失败: {e}")
            await manager.broadcast({
                "type": "error",
                "message": f"❌ 生成项目代码失败: {str(e)}"
            })

        project.artifacts = artifacts
        print(f"[DEBUG] 项目 {project_id} 文档生成完成，成功保存 {len(saved_files)} 个，失败 {len(errors)} 个")

        # 记录错误日志
        if errors:
            error_msg = f"文档生成完成，成功 {len(saved_files)} 个，但 {len(errors)} 个失败: " + ", ".join(errors.keys())
            await db.create_log(project_id=project_id, level="warning", message=error_msg)
        else:
            await db.create_log(project_id=project_id, level="info", message=f"所有文档生成成功，共 {len(saved_files)} 个文件")

    except Exception as e:
        print(f"生成项目文档失败: {e}")
        import traceback
        traceback.print_exc()
        await db.create_log(project_id=project_id, level="error", message=f"文档生成异常: {str(e)}")


async def _hold_phase_meeting(task, project_id, agents, manager, db):
    """在 Agent 完成阶段工作后召开会议（使用 phase 类型前缀）"""
    from agents.agent_registry import AgentRegistry
    from agents.meeting_manager import get_meeting_manager, AgendaItem

    agent_role = task["agent_role"]

    # 定义会议规则：哪些 Agent 完成后需要开会
    phase_meetings = {
        "产品经理": {
            "topic": "需求确认与对齐会议",
            "agenda": [AgendaItem.STATUS_SYNC, AgendaItem.DECISION_MAKING],
            "project_phase": "requirement"
        },
        "架构师": {
            "topic": "技术架构评审会议",
            "agenda": [AgendaItem.STATUS_SYNC, AgendaItem.DECISION_MAKING],
            "project_phase": "architecture"
        },
        "工程师": {
            "topic": "开发方案对齐会议",
            "agenda": [AgendaItem.STATUS_SYNC],
            "project_phase": "development"
        }
    }

    # 跳过不需要开会的阶段
    if agent_role not in phase_meetings:
        return

    meeting_config = phase_meetings[agent_role]

    # 获取会议管理器检查会议间隔（统一检查）
    meeting_manager = get_meeting_manager()
    now = datetime.now()
    for agent in agents:
        if agent.name in meeting_manager.last_meeting_time:
            elapsed = (now - meeting_manager.last_meeting_time[agent.name]).total_seconds()
            if elapsed < 60:
                print(f"[DEBUG] {agent.name} 最近刚开过会，跳过阶段会议")
                return

    # 获取所有活跃的 Agent 对象
    from agents import ProductManagerV2, ArchitectV2, EngineerV2, ProjectManagerV2, CodeReviewerV2
    agent_classes = {
        "产品经理": ProductManagerV2,
        "架构师": ArchitectV2,
        "工程师": EngineerV2,
        "项目经理": ProjectManagerV2,
        "代码审查专员": CodeReviewerV2
    }

    # 从数据库获取最新的代理状态
    tasks = await db.list_tasks(project_id)
    agent_status_map = {}
    for task in tasks:
        agent_name = task["agent_name"]
        if agent_name not in agent_status_map:
            agent_status_map[agent_name] = {
                "progress": task["progress"],
                "current_task": task["current_task"],
                "status": task["status"]
            }
        elif task["progress"] > agent_status_map[agent_name]["progress"]:
            # 使用进度更大的任务状态
            agent_status_map[agent_name] = {
                "progress": task["progress"],
                "current_task": task["current_task"],
                "status": task["status"]
            }

    active_agents = []
    for ag in agents:
        agent_class = agent_classes.get(ag.role)
        if agent_class and ag.status != "error":
            # 从数据库更新代理状态
            if ag.name in agent_status_map:
                ag.progress = agent_status_map[ag.name]["progress"]
                ag.current_task = agent_status_map[ag.name]["current_task"]
                ag.status = agent_status_map[ag.name]["status"]
            active_agents.append(ag)

    if not active_agents:
        return

    print(f"[DEBUG] 召开阶段会议: {meeting_config['topic']}")

    # 召开会议
    from agents.base_agent import BaseAgent
    agent_instances = []

    for ag in active_agents:
        agent_instance = agent_class(ag.name)
        agent_instance.set_database(db)
        agent_instance.set_project_id(project_id)
        # 复制状态（带默认值防止 None）
        agent_instance.status = ag.status or "idle"
        agent_instance.current_task = ag.current_task or "准备中"
        agent_instance.progress = ag.progress or 0.0
        # 确保任务历史有数据
        agent_instance.task_history = getattr(ag, 'task_history', []) or []
        if not agent_instance.task_history and agent_instance.current_task != "准备中":
            # 如果没有任务历史但当前有任务，添加一条记录
            agent_instance.task_history.append({
                "task_name": agent_instance.current_task,
                "progress": agent_instance.progress,
                "timestamp": datetime.now().isoformat()
            })
        agent_instances.append(agent_instance)

    # 合并的会议持久化回调（支持原有会议和自动化会议）
    async def unified_meeting_persistence_callback(meeting_data):
        if meeting_data and meeting_data.get("meeting_id"):
            try:
                db.create_meeting(
                    project_id=project_id,
                    meeting_id=meeting_data.get("meeting_id"),
                    topic=meeting_data.get("topic"),
                    status=meeting_data.get("status"),
                    participants=meeting_data.get("participants", []),
                    decisions=meeting_data.get("decisions", []),
                    summary=" | ".join(meeting_data.get("notes", []))
                )
                print(f"[DEBUG] 会议记录已保存: {meeting_data.get('meeting_id')}")
            except Exception as e:
                print(f"[ERROR] 保存会议记录失败: {e}")

    meeting_manager.set_persistence_callback(unified_meeting_persistence_callback)

    # 召开会议
    await _hold_meeting_sync(
        agents=agent_instances,
        project_id=project_id,
        manager=manager,
        db=db,
        topic=meeting_config['topic'],
        agenda=meeting_config['agenda'],
        project_phase=meeting_config['project_phase']
    )


async def _hold_meeting_sync(agents, project_id, manager, db, topic, agenda, project_phase=None):
    """同步召开会议（使用 phase 类型前缀）"""
    from agents.meeting_manager import get_meeting_manager

    meeting_manager = get_meeting_manager()

    # 创建会议（使用 phase 类型前缀，区分自动化会议）
    meeting_id = meeting_manager.schedule_meeting(
        topic=topic,
        participants=[agent.name for agent in agents],
        agenda=agenda,
        skip_interval_check=True,  # 已经在外部检查过间隔
        meeting_type="phase"
    )

    if not meeting_id:
        return

    print(f"[Meeting] 会议 {meeting_id} 开始: {topic}")

    # 计算项目总体进度（所有代理进度的平均值）
    total_progress = sum(agent.progress for agent in agents if agent.progress is not None)
    avg_progress = total_progress / len(agents) if agents else 0.0

    # 广播会议开始（包含参与者信息）
    await manager.broadcast({
        "type": "meeting_started",
        "project_id": project_id,
        "meeting_id": meeting_id,
        "topic": topic,
        "agenda": [item.value for item in agenda],
        "participants": [
            {
                "name": agent.name,
                "role": agent.role,
                "status": agent.status,
                "current_task": agent.current_task,
                "progress": agent.progress
            }
            for agent in agents
        ]
    })

    # Agent 加入会议并同步状态
    for agent in agents:
        await agent.join_meeting(meeting_id)
        await agent.sync_meeting_status(meeting_id)

    # 广播参与者状态更新
    await manager.broadcast({
        "type": "meeting_participants_update",
        "meeting_id": meeting_id,
        "participants": [
            {
                "name": agent.name,
                "role": agent.role,
                "status": agent.status,
                "current_task": agent.current_task,
                "progress": agent.progress
            }
            for agent in agents
        ]
    })

    # 处理议程
    for agenda_item in agenda:
        await _process_agenda_item_sync(agents, meeting_id, agenda_item, project_id, manager)

    # 完成会议
    summary = f"{topic} - 完成"
    await agents[0].complete_meeting(meeting_id, summary)

    # 获取会议记录（用于广播详细信息）
    meeting_manager = get_meeting_manager()
    meeting = meeting_manager.get_meeting(meeting_id)

    # 收集参与者最终状态
    participants_status = []
    for agent in agents:
        participants_status.append({
            "name": agent.name,
            "role": agent.role,
            "status": agent.status,
            "current_task": agent.current_task,
            "progress": agent.progress
        })

    # 广播会议完成（包含详细信息）
    completion_message = {
        "type": "meeting_completed",
        "project_id": project_id,
        "meeting_id": meeting_id,
        "summary": summary,
        "participants_status": participants_status
    }

    # 添加会议决策和笔记（如果有）
    if meeting:
        completion_message["decisions"] = meeting.decisions
        completion_message["notes"] = meeting.notes[-5:] if meeting.notes else []  # 最后5条笔记
        completion_message["action_items"] = meeting.action_items

    await manager.broadcast(completion_message)

    print(f"[Meeting] 会议 {meeting_id} 已完成")

    # 更新项目进度（会议后所有代理进度的平均值）
    avg_progress = sum(agent.progress for agent in agents if agent.progress is not None) / len(agents) if agents else 0.0
    await db.update_project_status(project_id, "processing", progress=avg_progress)

    # 只在项目完成时进行完整性检查，避免重复检查
    # 会议后不再进行完整性检查，改为在项目完成时统一检查


async def _process_agenda_item_sync(agents, meeting_id, agenda_item, project_id, manager):
    """处理会议议程项（增强版：广播详细状态）"""
    from agents.meeting_manager import get_meeting_manager, AgendaItem

    meeting_manager = get_meeting_manager()

    if agenda_item == AgendaItem.STATUS_SYNC:
        await manager.broadcast({
            "type": "meeting_agenda",
            "project_id": project_id,
            "meeting_id": meeting_id,
            "agenda_item": "status_sync",
            "message": "正在同步各Agent状态..."
        })

        # 逐个同步状态并广播
        agent_statuses = []
        for agent in agents:
            await agent.sync_meeting_status(meeting_id)

            # 获取 Agent 的准备好的发言内容
            insights = await agent._prepare_meeting_insights()

            agent_statuses.append({
                "name": agent.name,
                "role": agent.role,
                "status": agent.status or "待命",
                "current_task": agent.current_task or "等待任务",
                "progress": agent.progress if agent.progress is not None else 0.0,
                "insights": insights
            })

        # 广播所有 Agent 的详细状态
        await manager.broadcast({
            "type": "meeting_status_synced",
            "meeting_id": meeting_id,
            "agents": agent_statuses
        })

    elif agenda_item == AgendaItem.DECISION_MAKING:
        await manager.broadcast({
            "type": "meeting_agenda",
            "project_id": project_id,
            "agenda_item": "decision_making",
            "message": "正在制定决策..."
        })

        # 提出关键决策
        decisions = []
        for agent in agents:
            if agent.current_task and agent.progress >= 1.0:
                decision_desc = f"{agent.name}已完成{agent.current_task}"
                await agent.propose_decision(
                    meeting_id=meeting_id,
                    decision_type="phase_completion",
                    description=decision_desc,
                    requires_consensus=False
                )
                decisions.append(decision_desc)

        print(f"[Meeting] 阶段会议决策: {'; '.join(decisions)}")


async def regenerate_single_artifact(
    project_id: str,
    projects: Dict,
    db,
    manager,
    DEFAULT_OUTPUT_DIR: str,
    artifact_name: str,
    retry_mode: str = "basic"
):
    """重新生成单个文件，支持多种重试模式

    Args:
        project_id: 项目ID
        projects: 内存中的项目字典
        db: 数据库实例
        manager: WebSocket 连接管理器
        DEFAULT_OUTPUT_DIR: 默认输出目录
        artifact_name: 要重新生成的文件名
        retry_mode: 重试模式 - basic(基础), smart(智能), fallback(备用)

    Returns:
        生成的内容
    """
    async def generate_with_retry(mode: str):
        """根据模式执行生成"""
        max_retries = 3
        last_error = None

        for attempt in range(max_retries):
            try:
                await manager.broadcast({
                    "type": "regenerate_progress",
                    "project_id": project_id,
                    "file_name": artifact_name,
                    "status": "generating",
                    "retry_attempt": attempt + 1,
                    "retry_max": max_retries,
                    "message": f"🔄 正在生成 {artifact_name} (第 {attempt + 1}/{max_retries} 次)..."
                })

                project = projects[project_id]
                output_dir = getattr(project, 'output_dir', DEFAULT_OUTPUT_DIR)
                project_dir = Path(output_dir) / project_id
                project_dir.mkdir(parents=True, exist_ok=True)

                pm = ProductManagerV2("张明")
                arch = ArchitectV2("李华")
                eng = EngineerV2("王伟")
                proj_mgr = ProjectManagerV2("刘芳")

                # 为所有Agent设置数据库连接
                for agent in [pm, arch, eng, proj_mgr]:
                    agent.set_database(db)
                    agent.set_project_id(project_id)

                # 映射文件名到生成方法（不立即调用，在循环中调用）
                file_generators = {
                    "用户故事.md": ("document", pm.generate_user_stories, (project.requirement,)),
                    "产品需求文档.md": ("document", pm.generate_product_requirements, (project.requirement,)),
                    "技术架构.md": ("document", arch.generate_architecture_doc, (project.tech_stack, project.requirement)),
                    "API文档.md": ("document", arch.generate_api_doc, ()),
                    "项目计划.md": ("document", proj_mgr.generate_project_plan, (project.requirement, project.tech_stack)),
                    "项目状态报告.md": ("document", proj_mgr.generate_status_report, (project.requirement,)),
                }

                if artifact_name not in file_generators:
                    # 检查是否是代码文件 - 逐个生成单个代码文件
                    code_file_queue = await eng._get_code_file_queue(
                        project.requirement,
                        project.tech_stack,
                        project.project_type if hasattr(project, 'project_type') else "Web应用"
                    )

                    # 查找要生成的代码文件
                    code_file_info = None
                    for filename, generate_method, args in code_file_queue:
                        if filename == artifact_name:
                            code_file_info = (filename, generate_method, args)
                            break

                    if code_file_info:
                        filename, generate_method, args = code_file_info
                        content = await generate_method(*args)
                        file_type = "code"
                        code_dir = project_dir / "src"
                        code_dir.mkdir(exist_ok=True)
                        file_path = code_dir / artifact_name
                    else:
                        raise ValueError(f"不支持的文件类型: {artifact_name}")
                else:
                    file_type, generate_method, args = file_generators[artifact_name]
                    content = await generate_method(*args)
                    file_path = project_dir / artifact_name

                return content, file_path

            except Exception as e:
                last_error = e
                print(f"[ERROR] 生成 {artifact_name} 第 {attempt + 1} 次失败: {e}")

                if mode == "smart" and attempt < max_retries - 1:
                    # 智能重试：分析错误
                    await manager.broadcast({
                        "type": "regenerate_progress",
                        "project_id": project_id,
                        "file_name": artifact_name,
                        "status": "info",
                        "message": f"🔍 分析错误: {str(e)[:50]}..."
                    })

                elif mode == "fallback" and attempt < max_retries - 1:
                    # 备用策略：调整参数
                    await manager.broadcast({
                        "type": "regenerate_progress",
                        "project_id": project_id,
                        "file_name": artifact_name,
                        "status": "info",
                        "message": f"⚡ 应用备用重试策略..."
                    })

        # 所有重试都失败
        raise last_error if last_error else Exception("生成失败")

    try:
        content, file_path = await generate_with_retry(retry_mode)

        # 保存到磁盘
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        # 更新数据库
        db.update_artifact(
            project_id=project_id,
            name=artifact_name,
            content=content,
            file_path=str(file_path)
        )

        # 更新内存
        project = projects[project_id]
        project.artifacts[artifact_name] = content

        mode_names = {
            "basic": "基础重试",
            "smart": "智能重试",
            "fallback": "备用策略重试"
        }

        await manager.broadcast({
            "type": "regenerate_progress",
            "project_id": project_id,
            "file_name": artifact_name,
            "status": "completed",
            "content": content,
            "message": f"✅ 已重新生成并保存: {artifact_name} (使用{mode_names[retry_mode]})"
        })

        print(f"[DEBUG] 成功重新生成: {artifact_name}")

        return content

    except Exception as e:
        print(f"[ERROR] 重新生成 {artifact_name} 失败: {e}")
        import traceback
        traceback.print_exc()
        await manager.broadcast({
            "type": "error",
            "message": f"❌ 重新生成 {artifact_name} 失败: {str(e)}"
        })
        raise
