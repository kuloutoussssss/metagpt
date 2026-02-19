"""路由共享数据模型"""
from pydantic import BaseModel
from typing import List, Optional


class AgentStatus(BaseModel):
    """Agent 状态"""
    name: str
    role: str
    status: str  # idle, working, completed, error
    current_task: Optional[str] = None
    progress: float = 0.0


class ProjectStatus(BaseModel):
    """项目状态"""
    project_id: str
    requirement: str
    tech_stack: str
    project_type: str = "Web应用"
    template_id: Optional[str] = None
    status: str  # pending, processing, completed, error
    agents: List[AgentStatus]
    artifacts: dict
    created_at: str
    completed_at: Optional[str] = None
    output_path: Optional[str] = None
    output_dir: Optional[str] = None
