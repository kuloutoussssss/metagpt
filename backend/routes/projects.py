"""项目管理路由"""
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path
import asyncio
from auth import require_auth
from routes.models import ProjectStatus, AgentStatus
from security import validate_requirement, sanitize_html, validate_project_id
from templates import get_template_library
from cache import get_cache_manager
from database.database import db
from logger_config import logger

router = APIRouter()

# 数据模型
class ProjectRequest(BaseModel):
    requirement: str
    tech_stack: str = "Python"
    project_type: str = "Web应用"
    output_dir: Optional[str] = None
    template_id: Optional[str] = None
    use_cache: bool = True

class DeleteProjectsRequest(BaseModel):
    project_ids: List[str]

class AddRequirementRequest(BaseModel):
    """添加需求请求模型"""
    new_requirement: str
    description: str = ""  # 可选的需求描述

# 全局变量（在main.py中初始化）
projects_dict: Dict = {}
DEFAULT_OUTPUT_DIR = ""
_manager = None  # WebSocket连接管理器


@router.post("/")
async def create_project(request: ProjectRequest, current_user: str = Depends(require_auth)):
    """创建新项目"""
    # 验证输入
    validated_requirement = validate_requirement(request.requirement)

    # 如果使用了模板，应用模板的需求
    final_requirement = validated_requirement
    if request.template_id:
        template_library = get_template_library()
        template = template_library.get_template(request.template_id)
        if template:
            # 合并模板需求
            final_requirement = f"{template.requirement_template}\n\n用户自定义需求：\n{validated_requirement}"
            logger.info(f"使用模板: {template.name}")

    # 如果启用了缓存，检查缓存
    cache_used = False
    if request.use_cache:
        cache_manager = get_cache_manager()
        similar_results = cache_manager.get_similar_requirements(final_requirement, similarity_threshold=0.9)
        if similar_results:
            cache_used = True
            logger.info(f"找到 {len(similar_results)} 个相似需求的缓存结果")

    project_id = f"proj_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # 确定输出目录
    output_dir = request.output_dir if request.output_dir else DEFAULT_OUTPUT_DIR

    # 初始化项目（内存）
    from .models import ProjectStatus
    project_status = ProjectStatus(
        project_id=project_id,
        requirement=final_requirement,
        tech_stack=request.tech_stack,
        project_type=request.project_type,
        status="pending",
        agents=[],
        artifacts={},
        created_at=datetime.now().isoformat(),
        output_dir=output_dir
    )
    projects_dict[project_id] = project_status
    project_status.output_path = output_dir

    # 同步到 main.projects（供 WebSocket 使用）
    import main
    main.projects[project_id] = project_status

    # 保存到数据库
    logger.info(f"保存项目到数据库: {project_id}")
    await db.create_project(
        project_id=project_id,
        requirement=sanitize_html(final_requirement),
        tech_stack=sanitize_html(request.tech_stack),
        project_type=sanitize_html(request.project_type),
        status="pending",
        output_path=output_dir
    )

    # 记录审计日志
    import json
    await db.create_audit_log(
        user_id=None,
        action="create_project",
        resource_type="project",
        resource_id=project_id,
        details=json.dumps({
            "template_id": request.template_id,
            "cache_used": cache_used,
            "tech_stack": request.tech_stack,
            "project_type": request.project_type
        }),
        status="success"
    )

    return {
        "project_id": project_id,
        "message": "项目创建成功",
        "template_used": request.template_id,
        "cache_used": cache_used
    }


@router.get("/")
async def list_projects():
    """列出所有项目"""
    # 从数据库读取项目列表
    db_projects = await db.list_projects()

    # 批量获取所有项目的任务（避免N+1查询）
    project_ids = [p['id'] for p in db_projects]
    tasks_by_project = await db.list_tasks_batch(project_ids) if project_ids else {}

    # 同步到内存
    from .models import ProjectStatus, AgentStatus
    for project in db_projects:
        project_id = project['id']
        tasks = tasks_by_project.get(project_id, [])

        # 按agent_name分组任务，计算每个agent的进度
        agent_tasks = {}
        for task in tasks:
            agent_name = task.get('agent_name', 'Unknown')
            if agent_name not in agent_tasks:
                agent_tasks[agent_name] = {
                    'name': agent_name,
                    'role': task.get('agent_role', 'Worker'),
                    'tasks': [],
                    'total_progress': 0.0,
                    'task_count': 0
                }
            agent_tasks[agent_name]['tasks'].append(task)
            progress = task.get('progress', 0.0)
            if progress is None or progress == 'None':
                progress = 0.0
            try:
                agent_tasks[agent_name]['total_progress'] += float(progress)
            except (ValueError, TypeError):
                agent_tasks[agent_name]['total_progress'] += 0.0
            agent_tasks[agent_name]['task_count'] += 1

        # 构建agents列表
        agents = []
        for agent_name, agent_data in agent_tasks.items():
            avg_progress = agent_data['total_progress'] / agent_data['task_count'] if agent_data['task_count'] > 0 else 0.0
            agents.append(AgentStatus(
                name=agent_name,
                role=agent_data['role'],
                status=project['status'],  # agent状态跟随项目状态
                current_task=agent_data['tasks'][-1].get('current_task') if agent_data['tasks'] else None,
                progress=avg_progress
            ))

        # 如果项目状态是completed，确保所有agent进度为1.0
        if project['status'] == 'completed':
            for agent in agents:
                agent.progress = 1.0
            # 同时更新数据库中所有未完成的任务进度为1.0
            for task in tasks:
                progress = task.get('progress')
                if progress is None or progress == 'None':
                    progress = 0.0
                else:
                    try:
                        progress = float(progress)
                    except (ValueError, TypeError):
                        progress = 0.0
                if progress < 1.0:
                    await db.update_task_status(task['id'], 'completed', current_task=task.get('current_task'), progress=1.0)

        if project_id not in projects_dict:
            projects_dict[project_id] = ProjectStatus(
                project_id=project_id,
                requirement=project['requirement'],
                tech_stack=project['tech_stack'],
                project_type=project.get('project_type', 'Web应用'),
                status=project['status'],
                agents=agents,
                artifacts={},
                created_at=project['created_at'],
                completed_at=project.get('completed_at'),
                output_path=project.get('output_path'),
                output_dir=project.get('output_path')
            )
        else:
            # 更新已存在的项目的agents
            projects_dict[project_id].agents = agents

    return list(projects_dict.values())


@router.get("/{project_id}")
async def get_project(project_id: str):
    """获取项目状态"""
    # 先从数据库获取项目信息
    db_project = await db.get_project(project_id)

    # 如果数据库中存在但内存中不存在，创建内存对象
    if db_project and project_id not in projects_dict:
        from .models import ProjectStatus
        projects_dict[project_id] = ProjectStatus(
            project_id=project_id,
            requirement=db_project['requirement'],
            tech_stack=db_project['tech_stack'],
            project_type=db_project.get('project_type', 'Web应用'),
            status=db_project['status'],
            agents=[],
            artifacts={},
            created_at=db_project['created_at'],
            completed_at=db_project.get('completed_at'),
            output_path=db_project.get('output_path'),
            output_dir=db_project.get('output_path')
        )

    if project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 从数据库加载artifacts
    artifacts_list = await db.list_artifacts(project_id)
    artifacts = {}
    for artifact in artifacts_list:
        artifacts[artifact["name"]] = artifact["content"]

    # 更新项目对象中的artifacts
    project = projects_dict[project_id]
    project.artifacts = artifacts

    # 如果agents列表为空，从数据库加载任务并构建agents
    if not project.agents:
        from .models import AgentStatus
        tasks = await db.list_tasks(project_id)

        # 按agent_name分组任务，计算每个agent的进度
        agent_tasks = {}
        for task in tasks:
            agent_name = task.get('agent_name', 'Unknown')
            if agent_name not in agent_tasks:
                agent_tasks[agent_name] = {
                    'name': agent_name,
                    'role': task.get('agent_role', 'Worker'),
                    'tasks': [],
                    'total_progress': 0.0,
                    'task_count': 0
                }
            agent_tasks[agent_name]['tasks'].append(task)
            progress = task.get('progress', 0.0)
            if progress is None or progress == 'None':
                progress = 0.0
            try:
                agent_tasks[agent_name]['total_progress'] += float(progress)
            except (ValueError, TypeError):
                agent_tasks[agent_name]['total_progress'] += 0.0
            agent_tasks[agent_name]['task_count'] += 1

        # 构建agents列表
        agents = []
        for agent_name, agent_data in agent_tasks.items():
            avg_progress = agent_data['total_progress'] / agent_data['task_count'] if agent_data['task_count'] > 0 else 0.0
            agents.append(AgentStatus(
                name=agent_name,
                role=agent_data['role'],
                status=project.status,
                current_task=agent_data['tasks'][-1].get('current_task') if agent_data['tasks'] else None,
                progress=avg_progress
            ))

        # 如果项目状态是completed，确保所有agent进度为1.0
        if project.status == 'completed':
            for agent in agents:
                agent.progress = 1.0

        project.agents = agents

    return project


@router.get("/{project_id}/tasks")
async def list_project_tasks(project_id: str):
    """列出项目的所有任务"""
    if project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")
    return await db.list_tasks(project_id)


@router.get("/{project_id}/logs")
async def list_project_logs(project_id: str, limit: int = Query(50, ge=1, le=200)):
    """列出项目的运行日志"""
    # 验证项目 ID
    validated_project_id = validate_project_id(project_id)

    # 获取日志
    logs = await db.list_logs(project_id=validated_project_id, limit=limit)
    return logs


@router.delete("/{project_id}")
async def delete_project(project_id: str, current_user: str = Depends(require_auth)):
    """删除项目"""
    # 验证项目 ID
    validated_project_id = validate_project_id(project_id)

    logger.info(f"用户 {current_user} 删除项目: {validated_project_id}")

    # 检查项目是否存在于内存或数据库中
    project_exists = validated_project_id in projects_dict
    if not project_exists:
        # 尝试从数据库中获取项目
        project = await db.get_project(validated_project_id)
        if project:
            project_exists = True
    
    if not project_exists:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 清理WebSocket连接
    from websocket.connection import get_manager
    manager = get_manager()
    project_connections = manager.get_project_connections(validated_project_id)
    for conn_id, conn_info in project_connections:
        await manager.disconnect(conn_id)
        logger.info(f"已断开项目 {validated_project_id} 的WebSocket连接: {conn_id}")

    # 停止项目的所有后台任务（带超时）
    from websocket.connection import project_tasks
    if validated_project_id in project_tasks:
        for task in project_tasks[validated_project_id]:
            if not task.done():
                task.cancel()
                try:
                    await asyncio.wait_for(task, timeout=5.0)
                    logger.info(f"已取消项目 {validated_project_id} 的后台任务")
                except asyncio.TimeoutError:
                    logger.warning(f"项目 {validated_project_id} 的后台任务取消超时，强制清理")
                except asyncio.CancelledError:
                    logger.info(f"已取消项目 {validated_project_id} 的后台任务")
        del project_tasks[validated_project_id]

    # 从内存中删除（如果存在）
    if validated_project_id in projects_dict:
        del projects_dict[validated_project_id]

    # 从数据库中删除
    await db.delete_project(validated_project_id)

    return {"message": "项目删除成功"}


@router.delete("/")
async def delete_projects(request: DeleteProjectsRequest, current_user: str = Depends(require_auth)):
    """批量删除项目"""
    logger.info(f"用户 {current_user} 批量删除项目: {request.project_ids}")
    
    # 验证项目是否存在
    valid_projects = []
    for project_id in request.project_ids:
        if project_id in projects_dict:
            valid_projects.append(project_id)

    if not valid_projects:
        raise HTTPException(status_code=404, detail="没有找到有效的项目")

    # 停止所有项目的后台任务
    from websocket.connection import project_tasks
    for project_id in valid_projects:
        if project_id in project_tasks:
            for task in project_tasks[project_id]:
                if not task.done():
                    task.cancel()
                    logger.info(f"已取消项目 {project_id} 的后台任务")
            del project_tasks[project_id]

    # 先从数据库删除
    count = await db.delete_projects(valid_projects)
    
    # 数据库删除成功后，再从内存中删除
    for project_id in valid_projects:
        del projects_dict[project_id]

    return {"message": f"成功删除 {count} 个项目", "count": count}


@router.post("/{project_id}/regenerate/{file_name}")
async def regenerate_file(
    project_id: str,
    file_name: str,
    retry_mode: str = Query("basic", description="重试模式: basic(基础), smart(智能), fallback(备用)"),
    current_user: str = Depends(require_auth)
):
    """重新生成单个文件"""
    # 验证项目 ID
    validated_project_id = validate_project_id(project_id)

    # 验证文件名，防止路径遍历攻击
    import re
    if not re.match(r'^[\w\u4e00-\u9fa5\-\.]+\.(md|py|js|jsx|ts|tsx|json)$', file_name):
        raise HTTPException(status_code=400, detail="无效的文件名")

    # 验证重试模式
    valid_modes = ["basic", "smart", "fallback"]
    if retry_mode not in valid_modes:
        raise HTTPException(status_code=400, detail=f"无效的重试模式，可选: {', '.join(valid_modes)}")

    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    try:
        # 导入重试管理器的函数
        from retry_manager import regenerate_single_artifact

        # 获取 WebSocket 管理器
        from websocket.connection import get_manager
        manager = get_manager()

        # 根据重试模式显示不同消息
        mode_names = {
            "basic": "基础重试(3次)",
            "smart": "智能重试(带错误分析)",
            "fallback": "备用策略重试(带降级方案)"
        }

        # 广播开始消息
        await manager.broadcast({
            "type": "regenerate_progress",
            "project_id": validated_project_id,
            "file_name": file_name,
            "status": "started",
            "retry_mode": retry_mode,
            "message": f"🔄 开始重新生成文件: {file_name} (使用{mode_names[retry_mode]})"
        })

        # 调用重新生成函数，传入重试模式
        content = await regenerate_single_artifact(
            project_id=validated_project_id,
            projects=projects_dict,
            db=db,
            manager=manager,
            DEFAULT_OUTPUT_DIR=DEFAULT_OUTPUT_DIR,
            artifact_name=file_name,
            retry_mode=retry_mode
        )

        logger.info(f"用户 {current_user} 重新生成文件: {validated_project_id}/{file_name}, 模式: {retry_mode}")

        return {
            "message": f"文件 {file_name} 重新生成成功 (使用{mode_names[retry_mode]})",
            "file_name": file_name,
            "content": content,
            "retry_mode": retry_mode
        }

    except Exception as e:
        logger.error(f"重新生成文件失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"重新生成失败: {str(e)}")


@router.get("/{project_id}/memories")
async def get_project_memories(
    project_id: str,
    agent_name: str = None,
    memory_type: str = None,
    limit: int = 20,
    offset: int = 0,
    current_user: str = Depends(require_auth)
):
    """获取项目的记忆（支持分页）"""
    validated_project_id = validate_project_id(project_id)

    # 检查项目是否存在于数据库中
    project = await db.get_project(validated_project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    memories = await db.get_memories(
        project_id=validated_project_id,
        agent_name=agent_name,
        memory_type=memory_type,
        limit=limit,
        offset=offset
    )

    return {
        "project_id": validated_project_id,
        "memories": memories,
        "total": len(memories),
        "limit": limit,
        "offset": offset
    }


@router.get("/{project_id}/conversations")
async def get_project_conversations(
    project_id: str,
    agent_name: str = None,
    limit: int = 50,
    current_user: str = Depends(require_auth)
):
    """获取项目的对话历史"""
    validated_project_id = validate_project_id(project_id)

    # 检查项目是否存在于数据库中
    project = await db.get_project(validated_project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    conversations = await db.get_conversations(
        project_id=validated_project_id,
        agent_name=agent_name,
        limit=limit
    )

    return {
        "project_id": validated_project_id,
        "conversations": conversations,
        "total": len(conversations)
    }


@router.post("/{project_id}/requirement")
async def add_requirement(
    project_id: str,
    request: AddRequirementRequest,
    current_user: str = Depends(require_auth)
):
    """为已存在的项目添加新需求（增量开发）"""
    # 验证项目 ID
    validated_project_id = validate_project_id(project_id)

    # 验证新需求
    validated_new_requirement = validate_requirement(request.new_requirement)

    # 检查项目是否存在
    project = await db.get_project(validated_project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 检查项目是否在内存中
    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=400, detail="项目未加载到内存，请先刷新页面")

    try:
        # 获取 WebSocket 管理器
        from websocket.connection import get_manager
        manager = get_manager()

        # 广播开始消息
        await manager.broadcast({
            "type": "requirement_adding",
            "project_id": validated_project_id,
            "message": f"📝 正在添加新需求: {request.new_requirement[:50]}..."
        })

        # 更新项目需求（追加方式）
        existing_requirement = project["requirement"]
        updated_requirement = f"{existing_requirement}\n\n【新增需求】\n{validated_new_requirement}"

        if request.description:
            updated_requirement += f"\n\n需求说明: {request.description}"

        # 更新数据库
        await db.update_requirement(
            project_id=validated_project_id,
            requirement=updated_requirement
        )

        # 更新内存中的项目状态
        projects_dict[validated_project_id].requirement = updated_requirement

        # 创建新任务：添加需求任务
        task_id = f"task_add_req_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        await db.create_task(
            project_id=validated_project_id,
            name=f"添加需求: {request.new_requirement[:30]}...",
            agent_name="张明",
            agent_role="产品经理",
            status="pending"
        )

        # 创建架构师任务
        await db.create_task(
            project_id=validated_project_id,
            name="评估新需求对架构的影响",
            agent_name="李华",
            agent_role="架构师",
            status="pending"
        )

        # 创建工程师任务
        await db.create_task(
            project_id=validated_project_id,
            name="实现新功能",
            agent_name="王伟",
            agent_role="工程师",
            status="pending"
        )

        # 将项目状态从 completed 改为 processing（在任务创建成功后）
        if project["status"] == "completed":
            await db.update_project_status(validated_project_id, "processing", progress=0.8)
            projects_dict[validated_project_id].status = "processing"

        # 记录日志
        await db.create_log(
            project_id=validated_project_id,
            level="info",
            message=f"用户 {current_user} 添加了新需求: {request.new_requirement[:50]}..."
        )

        # 触发项目恢复执行（开始处理新需求）
        from retry_manager import resume_project_execution
        from websocket.connection import get_manager
        manager = get_manager()
        asyncio.create_task(resume_project_execution(
            project_id=validated_project_id,
            projects=projects_dict,
            db=db,
            manager=manager,
            DEFAULT_OUTPUT_DIR=DEFAULT_OUTPUT_DIR
        ))

        logger.info(f"用户 {current_user} 为项目 {validated_project_id} 添加了新需求")

        return {
            "message": "新需求已添加，系统将开始处理",
            "project_id": validated_project_id,
            "new_requirement": request.new_requirement,
            "updated_requirement": updated_requirement,
            "status": "processing",
            "tasks_created": [task_id]
        }

    except Exception as e:
        logger.error(f"添加需求失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"添加需求失败: {str(e)}")


@router.get("/learnings/{agent_name}")
async def get_agent_learnings(
    agent_name: str,
    learning_type: str = None,
    limit: int = 20,
    current_user: str = Depends(require_auth)
):
    """获取Agent的经验学习"""
    learnings = await db.get_learnings(
        agent_name=agent_name,
        learning_type=learning_type,
        limit=limit
    )

    return {
        "agent_name": agent_name,
        "learnings": learnings,
        "total": len(learnings)
    }


class CreateLearningRequest(BaseModel):
    """创建学习请求"""
    agent_name: str
    agent_role: str
    learning_type: str  # success_pattern/error_avoidance/best_practice
    context_pattern: str
    lesson: str
    effectiveness_score: float = 0.8


@router.post("/learnings")
async def create_learning(
    request: CreateLearningRequest,
    current_user: str = Depends(require_auth)
):
    """手动创建Agent的经验学习"""
    await db.create_learning(
        agent_name=request.agent_name,
        agent_role=request.agent_role,
        learning_type=request.learning_type,
        context_pattern=request.context_pattern,
        lesson=request.lesson,
        effectiveness_score=request.effectiveness_score
    )

    logger.info(f"用户 {current_user} 为 Agent {request.agent_name} 创建学习: {request.lesson[:50]}")

    return {
        "message": "学习创建成功",
        "agent_name": request.agent_name,
        "learning_type": request.learning_type
    }


@router.delete("/{project_id}/memories")
async def clear_project_memories(
    project_id: str,
    current_user: str = Depends(require_auth)
):
    """清除项目的记忆"""
    validated_project_id = validate_project_id(project_id)

    # 检查项目是否存在于数据库中
    project = await db.get_project(validated_project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    await db.delete_project_memories(validated_project_id)
    await db.delete_project_conversations(validated_project_id)

    logger.info(f"用户 {current_user} 清除项目记忆: {validated_project_id}")

    return {"message": "项目记忆已清除"}


@router.post("/logs/cleanup")
async def cleanup_logs(current_user: str = Depends(require_auth)):
    """清理历史脏数据日志（简单的 agent 名称）"""
    logger.info(f"用户 {current_user} 请求清理脏数据日志")

    try:
        count = await db.cleanup_dirty_logs()
        logger.info(f"已清理 {count} 条脏数据日志")
        return {"message": f"已清理 {count} 条脏数据日志", "count": count}
    except Exception as e:
        logger.error(f"清理脏数据日志失败: {e}")
        raise HTTPException(status_code=500, detail=f"清理失败: {str(e)}")


@router.get("/{project_id}/memories/scored")
async def get_scored_memories(
    project_id: str,
    agent_name: str = None,
    memory_type: str = None,
    limit: int = 20,
    current_user: str = Depends(require_auth)
):
    """获取带智能评分的记忆"""
    validated_project_id = validate_project_id(project_id)

    # 检查项目是否存在于数据库中
    project = await db.get_project(validated_project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    memories = await db.get_memories_with_scores(
        project_id=validated_project_id,
        agent_name=agent_name,
        memory_type=memory_type,
        limit=limit
    )

    return {
        "project_id": validated_project_id,
        "memories": memories,
        "total": len(memories)
    }


@router.post("/memories/update-importance")
async def update_memory_importance(
    current_user: str = Depends(require_auth)
):
    """自动更新记忆重要性"""
    updated_count = await db.update_memory_importance_auto()

    logger.info(f"用户 {current_user} 自动更新记忆重要性: 更新了 {updated_count} 条")

    return {
        "message": "记忆重要性已更新",
        "updated_count": updated_count
    }


@router.post("/memories/cleanup")
async def cleanup_memories(
    days_threshold: int = 90,
    min_score: float = 0.1,
    current_user: str = Depends(require_auth)
):
    """清理低分度的旧记忆"""
    deleted_count = await db.cleanup_old_memories(
        days_threshold=days_threshold,
        min_score=min_score
    )

    logger.info(f"用户 {current_user} 清理旧记忆: 删除了 {deleted_count} 条")

    return {
        "message": f"已清理 {deleted_count} 条低分度记忆",
        "deleted_count": deleted_count
    }


@router.get("/{project_id}/checkpoints")
async def list_checkpoints(
    project_id: str,
    current_user: str = Depends(require_auth)
):
    """列出项目的所有检查点"""
    validated_project_id = validate_project_id(project_id)

    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    checkpoints = await db.list_checkpoints(validated_project_id)

    return {
        "project_id": validated_project_id,
        "checkpoints": checkpoints,
        "total": len(checkpoints)
    }


@router.post("/{project_id}/checkpoints/{checkpoint_name}")
async def create_checkpoint(
    project_id: str,
    checkpoint_name: str,
    current_user: str = Depends(require_auth)
):
    """创建项目检查点"""
    validated_project_id = validate_project_id(project_id)

    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    project = projects_dict[validated_project_id]
    tasks = await db.list_tasks(validated_project_id)

    # 找出已完成的Agent
    completed_agents = [t["agent_name"] for t in tasks if t["status"] == "completed"]

    # 找出当前执行到第几个Agent
    current_agent_index = len(completed_agents)

    # 保存快照数据
    snapshot_data = {
        "requirement": project.requirement,
        "tech_stack": project.tech_stack,
        "project_type": project.project_type,
        "status": project.status,
        "artifacts_count": len(project.artifacts)
    }

    await db.create_checkpoint(
        project_id=validated_project_id,
        checkpoint_name=checkpoint_name,
        completed_agents=completed_agents,
        current_agent_index=current_agent_index,
        project_status=project.status,
        snapshot_data=snapshot_data
    )

    logger.info(f"用户 {current_user} 创建检查点: {validated_project_id}/{checkpoint_name}")

    return {
        "message": f"检查点 '{checkpoint_name}' 创建成功",
        "completed_agents": completed_agents,
        "current_agent_index": current_agent_index
    }


@router.post("/{project_id}/resume")
async def resume_project(
    project_id: str,
    from_checkpoint: bool = Query(True, description="是否从检查点恢复"),
    checkpoint_name: str = Query(None, description="指定检查点名称"),
    current_user: str = Depends(require_auth)
):
    """恢复/继续执行项目"""
    validated_project_id = validate_project_id(project_id)

    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    project = projects_dict[validated_project_id]

    # 如果要从检查点恢复
    start_from_index = 0
    checkpoint_info = None

    if from_checkpoint:
        if checkpoint_name:
            # 从指定检查点恢复
            checkpoints = await db.list_checkpoints(validated_project_id)
            checkpoint_info = next((cp for cp in checkpoints if cp["checkpoint_name"] == checkpoint_name), None)
        else:
            # 从最新检查点恢复
            checkpoint_info = await db.get_latest_checkpoint(validated_project_id)

        if checkpoint_info:
            start_from_index = checkpoint_info["current_agent_index"]
            logger.info(f"从检查点恢复项目: {validated_project_id}, 检查点: {checkpoint_info['checkpoint_name']}, 从索引 {start_from_index} 开始")
        else:
            logger.info(f"没有找到检查点，从头开始执行: {validated_project_id}")

    # 启动异步任务恢复项目执行
    import asyncio
    asyncio.create_task(_resume_project_execution(
        validated_project_id,
        start_from_index,
        checkpoint_info
    ))

    return {
        "message": "项目恢复执行已启动",
        "project_id": validated_project_id,
        "from_checkpoint": checkpoint_info["checkpoint_name"] if checkpoint_info else None,
        "start_from_index": start_from_index
    }


async def _resume_project_execution(
    project_id: str,
    start_from_index: int,
    checkpoint_info: dict = None
):
    """后台异步执行项目恢复"""
    global projects_dict, db, llm_client, DEFAULT_OUTPUT_DIR

    from websocket.connection import get_manager, project_tasks
    from agents import ProductManagerV2, ArchitectV2, EngineerV2, ProjectManagerV2, CodeReviewerV2
    from agents.agent_registry import AgentRegistry
    from logger_config import logger

    manager = get_manager()

    # 创建并注册后台任务，以便取消
    async def execution_wrapper():
        try:
            await _execute_resume(project_id, start_from_index, checkpoint_info)
        except Exception as e:
            logger.error(f"项目恢复执行异常: {project_id} - {e}")
        finally:
            # 完成后从任务列表中移除
            if project_id in project_tasks:
                task = project_tasks[project_id]
                if isinstance(task, list):
                    # 移除已完成的任务
                    project_tasks[project_id] = [t for t in task if not t.done()]
                    if not project_tasks[project_id]:
                        del project_tasks[project_id]
                elif task.done():
                    del project_tasks[project_id]

    task = asyncio.create_task(execution_wrapper())
    project_tasks[project_id] = [task]
    logger.info(f"已为项目 {project_id} 注册后台任务")


async def _execute_resume(
    project_id: str,
    start_from_index: int,
    checkpoint_info: dict = None
):
    """实际执行项目恢复"""
    global projects_dict, db, llm_client, DEFAULT_OUTPUT_DIR

    from websocket.connection import get_manager
    from agents import ProductManagerV2, ArchitectV2, EngineerV2, ProjectManagerV2, CodeReviewerV2
    from agents.agent_registry import AgentRegistry
    from logger_config import logger

    manager = get_manager()

    try:
        # 创建 Agents
        agents = [
            ProductManagerV2("张明"),
            ArchitectV2("李华"),
            EngineerV2("王伟"),
            ProjectManagerV2("刘芳"),
            CodeReviewerV2("赵敏")
        ]

        # 创建Agent注册表
        registry = AgentRegistry()

        # 为每个Agent设置数据库连接、项目ID和注册表
        for agent in agents:
            agent.set_database(db)
            agent.set_project_id(project_id)
            agent.set_registry(registry)
            agent.register_self()
            asyncio.create_task(agent.process_messages())

        # 更新项目状态
        from routes.models import AgentStatus
        projects_dict[project_id].agents = [
            AgentStatus(name=agent.name, role=agent.role, status="idle", progress=0.0)
            for agent in agents
        ]
        projects_dict[project_id].status = "processing"

        # 创建任务（仅当任务不存在时）
        existing_tasks = await db.list_tasks(project_id)
        if not existing_tasks:
            for agent in agents:
                await db.create_task(
                    project_id=project_id,
                    name=agent.role,
                    agent_name=agent.name,
                    agent_role=agent.role,
                    status="idle"
                )

        await manager.broadcast({
            "project_id": project_id,
            "type": "info",
            "message": f"🔄 项目恢复执行中，从第 {start_from_index + 1} 个Agent开始..."
        })

        projects_dict[project_id].status = "processing"

        async def update_callback(message):
            """更新回调函数"""
            await manager.broadcast({
                "project_id": project_id,
                **message
            })

            # 根据消息类型记录到数据库
            msg_type = message.get("type")

            if msg_type == "agent_update":
                # agent_update 消息不记录到日志，因为它们只是状态更新
                pass
            elif msg_type in ["info", "error", "file_generated"]:
                # 对于这些消息类型，记录 message 字段
                msg_text = message.get("message", "")
                log_level = "error" if msg_type in ["error"] else "info"
                if msg_text:  # 只记录非空消息
                    await db.create_log(
                        project_id=project_id,
                        level=log_level,
                        message=msg_text
                    )

        # 从指定Agent开始执行
        for idx, agent in enumerate(agents[start_from_index:], start=start_from_index):
            logger.info(f"[恢复] 开始执行 Agent: {agent.name} ({agent.role}), 索引: {idx}")

            tasks = await db.list_tasks(project_id)
            task = next((t for t in tasks if t["agent_name"] == agent.name), None)

            # 发送Agent开始执行的详细日志
            await manager.broadcast({
                "project_id": project_id,
                "type": "info",
                "message": f"🤖 {agent.name} ({agent.role}) 开始执行任务..."
            })

            # 加载该Agent的历史记忆
            await agent.load_memories(project_id)

            # 应用已学经验
            learnings = await agent.apply_learnings(projects_dict[project_id].requirement, project_id)
            if learnings:
                await manager.broadcast({
                    "project_id": project_id,
                    "type": "info",
                    "message": f"🧠 {agent.name} 应用 {len(learnings)} 条历史经验"
                })

            await agent.work(projects_dict[project_id].requirement, update_callback)
            logger.info(f"[恢复] Agent {agent.name} ({agent.role}) 执行完成")

            # 保存Agent的记忆
            await agent.save_memories(project_id)

            # 反思学习
            reflection = await agent.reflect(project_id)
            if reflection.get("summary"):
                await manager.broadcast({
                    "project_id": project_id,
                    "type": "info",
                    "message": f"💡 {agent.name} 完成反思: {reflection['summary']}"
                })

            # 发送Agent完成执行的详细日志
            await manager.broadcast({
                "project_id": project_id,
                "type": "info",
                "message": f"✅ {agent.name} ({agent.role}) 任务完成"
            })

            for ag in projects_dict[project_id].agents:
                if ag.name == agent.name:
                    ag.status = agent.status
                    ag.current_task = agent.current_task
                    ag.progress = agent.progress
                    break

            if task:
                await db.update_task_status(
                    task_id=task["id"],
                    status=agent.status,
                    current_task=agent.current_task,
                    progress=agent.progress
                )

        # 生成项目文档
        from retry_manager import generate_project_artifacts
        await generate_project_artifacts(
            project_id=project_id,
            projects=projects_dict,
            db=db,
            manager=manager,
            DEFAULT_OUTPUT_DIR=DEFAULT_OUTPUT_DIR,
            skip_existing=True  # 跳过已存在的文件
        )

        # 更新项目状态为完成
        projects_dict[project_id].status = "completed"
        projects_dict[project_id].completed_at = datetime.now().isoformat()
        output_dir = getattr(projects_dict[project_id], 'output_dir', DEFAULT_OUTPUT_DIR)
        project_dir = Path(output_dir) / project_id
        projects_dict[project_id].output_path = str(project_dir)

        await db.update_project_status(
            project_id=project_id,
            status="completed",
            progress=1.0,
            completed_at=datetime.now().isoformat()
        )

        # 获取生成的文件列表
        artifacts = []
        if project_dir.exists():
            for file_path in project_dir.rglob("*"):
                if file_path.is_file():
                    artifacts.append(str(file_path.relative_to(project_dir)))

        await manager.broadcast({
            "type": "project_completed",
            "project_id": project_id,
            "output_path": str(project_dir),
            "resumed": True,
            "artifacts": artifacts
        })

    except Exception as e:
        error_msg = str(e)
        logger.error(f"[恢复错误] 项目执行出错: {project_id} - {error_msg}")

        await manager.broadcast({
            "project_id": project_id,
            "type": "error",
            "message": f"❌ 项目恢复执行出错: {error_msg}"
        })

        await db.update_project_status(project_id, "error")
        await db.create_log(
            project_id=project_id,
            level="error",
            message=f"项目恢复执行出错: {error_msg}"
        )


def init_manager(connection_manager):
    """初始化WebSocket连接管理器

    Args:
        connection_manager: WebSocket连接管理器实例
    """
    global _manager
    _manager = connection_manager


@router.delete("/{project_id}/checkpoints/{checkpoint_id}")
async def delete_checkpoint(
    project_id: str,
    checkpoint_id: int,
    current_user: str = Depends(require_auth)
):
    """删除指定检查点"""
    validated_project_id = validate_project_id(project_id)

    if validated_project_id not in projects_dict:
        raise HTTPException(status_code=404, detail="项目不存在")

    await db.delete_checkpoint(checkpoint_id)

    logger.info(f"用户 {current_user} 删除检查点: {validated_project_id}/{checkpoint_id}")

    return {"message": "检查点删除成功"}
