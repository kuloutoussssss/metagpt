"""
数据库模块
使用 SQLite 进行数据持久化
使用 Repository 模式组织数据访问逻辑
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from .connection import DatabaseConnection
from .schema import init_tables, create_indexes
from .repositories import (
    ProjectRepository,
    TaskRepository,
    LogRepository,
    ArtifactRepository,
    AuditRepository,
    MemoryRepository,
    ConversationRepository,
    LearningRepository,
    CheckpointRepository,
    SharedContextRepository,
)
from .repositories.knowledge_repo import KnowledgeRepository
from .repositories.recommendation_repo import RecommendationRepository
from .repositories.collaboration_repo import CollaborationRepository
from .repositories.search_repo import SearchRepository
from .repositories.performance_repo import PerformanceRepository
from .repositories.security_repo import SecurityRepository
from .repositories.meeting_repo import MeetingRepository
from .statistics_repo import StatisticsRepository

logger = logging.getLogger(__name__)


class Database:
    """数据库管理类 - 统一访问入口"""

    def __init__(self, db_path: str = None):
        """
        初始化数据库

        Args:
            db_path: 数据库文件路径，默认为 backend/data/tasks.db
        """
        self.conn_mgr = DatabaseConnection(db_path)
        self._initialized = False

        # 初始化各个仓库
        self.projects = ProjectRepository(self.conn_mgr)
        self.tasks = TaskRepository(self.conn_mgr)
        self.logs = LogRepository(self.conn_mgr)
        self.artifacts = ArtifactRepository(self.conn_mgr)
        self.audit_logs = AuditRepository(self.conn_mgr)
        self.memories = MemoryRepository(self.conn_mgr)
        self.conversations = ConversationRepository(self.conn_mgr)
        self.learnings = LearningRepository(self.conn_mgr)
        self.checkpoints = CheckpointRepository(self.conn_mgr)
        self.shared_contexts = SharedContextRepository(self.conn_mgr)
        self.statistics = StatisticsRepository(self.conn_mgr)
        self.meetings = MeetingRepository(self.conn_mgr)
        self.knowledge = KnowledgeRepository(self.conn_mgr)
        self.recommendations = RecommendationRepository(self.conn_mgr)
        self.collaboration = CollaborationRepository(self.conn_mgr)
        self.search = SearchRepository(self.conn_mgr)
        self.performance = PerformanceRepository(self.conn_mgr)
        self.security = SecurityRepository(self.conn_mgr)

    async def initialize(self):
        """异步初始化数据库表结构"""
        if not self._initialized:
            async with self.conn_mgr.get_connection() as conn:
                await init_tables(conn)
                await create_indexes(conn)
            self._initialized = True

    # ========== 项目操作 ==========

    async def create_project(
        self,
        project_id: str,
        requirement: str,
        tech_stack: str,
        project_type: str,
        status: str = "pending",
        output_path: str = None
    ) -> None:
        """创建项目"""
        await self.projects.create(project_id, requirement, tech_stack, project_type, status, output_path)

    async def get_project(self, project_id: str) -> Optional[Dict]:
        """获取项目"""
        return await self.projects.get(project_id)

    async def list_projects(
        self,
        status: str = None,
        limit: int = None
    ) -> List[Dict]:
        """列出项目"""
        return await self.projects.list(status, limit)

    async def update_project_status(
        self,
        project_id: str,
        status: str,
        progress: float = None,
        completed_at: str = None
    ) -> None:
        """更新项目状态"""
        await self.projects.update_status(project_id, status, progress, completed_at)

    async def update_requirement(
        self,
        project_id: str,
        requirement: str
    ) -> None:
        """更新项目需求"""
        await self.projects.update_requirement(project_id, requirement)

    async def delete_project(self, project_id: str) -> None:
        """删除项目"""
        await self.projects.delete(project_id)

    async def delete_projects(self, project_ids: List[str]) -> None:
        """批量删除项目"""
        await self.projects.delete_batch(project_ids)

    # ========== 任务操作 ==========

    async def create_task(
        self,
        project_id: str,
        name: str,
        agent_name: str,
        agent_role: str,
        status: str = "pending"
    ) -> None:
        """创建任务"""
        await self.tasks.create(project_id, name, agent_name, agent_role, status)

    async def get_task(self, task_id: int) -> Optional[Dict]:
        """获取任务"""
        return await self.tasks.get(task_id)

    async def list_tasks(self, project_id: str = None, status: str = None) -> List[Dict]:
        """列出任务"""
        return await self.tasks.list(project_id, status)

    async def list_tasks_batch(self, project_ids: List[str]) -> Dict[str, List[Dict]]:
        """批量获取多个项目的任务"""
        return await self.tasks.list_batch(project_ids)

    async def update_task_status(
        self,
        task_id: int,
        status: str,
        current_task: str = None,
        progress: float = None,
        error_message: str = None
    ) -> None:
        """更新任务状态"""
        await self.tasks.update_status(task_id, status, current_task, progress, error_message)

    async def update_tasks_status(
        self,
        task_ids: List[int],
        status: str,
        progress: float = None
    ) -> None:
        """批量更新任务状态"""
        await self.tasks.update_status_batch(task_ids, status, progress)

    async def delete_task(self, task_id: int) -> None:
        """删除任务"""
        await self.tasks.delete(task_id)

    async def delete_tasks(self, project_id: str = None, status: str = None) -> None:
        """批量删除任务"""
        await self.tasks.delete_batch(project_id, status)

    async def reset_tasks_by_mode(self, task_ids: List[int], mode: str = "full") -> int:
        """批量按模式重置任务"""
        return await self.tasks.reset_by_mode(task_ids, mode)

    # ========== 日志操作 ==========

    async def create_log(
        self,
        project_id: str,
        level: str,
        message: str
    ) -> None:
        """创建日志"""
        await self.logs.create(project_id, level, message)

    async def list_logs(
        self,
        project_id: str = None,
        level: str = None,
        limit: int = None
    ) -> List[Dict]:
        """列出日志"""
        return await self.logs.list(project_id, level, limit)

    async def delete_logs(self, project_id: str = None, before_date: str = None) -> None:
        """删除日志"""
        await self.logs.delete(project_id, before_date)

    async def cleanup_dirty_logs(self, pattern: str = r"^[\u4e00-\u9fa5]{2,4}$") -> int:
        """
        清理脏数据日志（匹配简单中文名的日志）

        Args:
            pattern: 正则表达式模式，默认匹配2-4个中文字符

        Returns:
            删除的日志数量
        """
        return await self.logs.cleanup_dirty_logs(pattern)

    # ========== 工件操作 ==========

    async def create_artifact(
        self,
        project_id: str,
        name: str,
        type: str,
        content: str = None,
        file_path: str = None
    ) -> None:
        """创建工件"""
        await self.artifacts.create(project_id, name, type, content, file_path)

    async def get_artifact(self, artifact_id: int) -> Optional[Dict]:
        """获取工件"""
        return await self.artifacts.get(artifact_id)

    async def list_artifacts(
        self,
        project_id: str = None,
        type: str = None
    ) -> List[Dict]:
        """列出工件"""
        return await self.artifacts.list(project_id, type)

    async def get_artifact_by_name(self, project_id: str, name: str) -> Optional[Dict]:
        """根据项目ID和文件名获取工件"""
        return await self.artifacts.get_by_name(project_id, name)

    async def update_artifact(
        self,
        project_id: str,
        name: str,
        content: str = None,
        file_path: str = None
    ) -> None:
        """更新工件（基于项目ID和文件名）"""
        await self.artifacts.update(project_id, name, content, file_path)

    async def delete_artifact(self, artifact_id: int) -> None:
        """删除工件"""
        await self.artifacts.delete(artifact_id)

    async def delete_artifacts(self, project_id: str = None, type: str = None) -> None:
        """批量删除工件"""
        await self.artifacts.delete_batch(project_id, type)

    # ========== 统计操作 ==========

    async def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return await self.statistics.get()

    # ========== 审计日志方法 ==========

    async def create_audit_log(
        self,
        user_id: Optional[str],
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success"
    ) -> int:
        """创建审计日志"""
        return await self.audit_logs.create(
            user_id, action, resource_type, resource_id,
            details, ip_address, user_agent, status
        )

    async def get_audit_logs(
        self,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """获取审计日志"""
        return await self.audit_logs.get(user_id, action, resource_type, limit, offset)

    async def get_audit_statistics(self, days: int = 30) -> Dict[str, Any]:
        """获取审计统计信息"""
        return await self.audit_logs.get_statistics(days)

    # ========== Agent记忆操作 ==========

    async def create_memory(
        self,
        project_id: str,
        agent_name: str,
        agent_role: str,
        memory_type: str,
        memory_key: str,
        memory_value: str,
        importance: int = 5
    ) -> None:
        """创建Agent记忆"""
        await self.memories.create(
            project_id, agent_name, agent_role,
            memory_type, memory_key, memory_value, importance
        )

    async def get_memories(
        self,
        project_id: str = None,
        agent_name: str = None,
        memory_type: str = None,
        memory_key: str = None,
        limit: int = None,
        offset: int = 0
    ) -> List[Dict]:
        """获取Agent记忆（支持分页）"""
        return await self.memories.get(project_id, agent_name, memory_type, memory_key, limit, offset)

    async def update_memory_access(self, memory_id: int) -> None:
        """更新记忆访问计数和时间"""
        await self.memories.update_access(memory_id)

    async def calculate_memory_score(self, memory_id: int) -> float:
        """计算记忆智能评分"""
        return await self.memories.calculate_score(memory_id)

    async def get_memories_with_scores(
        self,
        project_id: str = None,
        agent_name: str = None,
        memory_type: str = None,
        limit: int = None
    ) -> List[Dict]:
        """获取带智能评分的记忆"""
        return await self.memories.get_with_scores(project_id, agent_name, memory_type, limit)

    async def update_memory_importance_auto(self) -> int:
        """自动更新记忆重要性"""
        return await self.memories.update_importance_auto()

    async def delete_memory(self, memory_id: int) -> None:
        """删除记忆"""
        await self.memories.delete(memory_id)

    async def delete_project_memories(self, project_id: str) -> None:
        """删除项目的所有记忆"""
        await self.memories.delete_by_project(project_id)

    async def cleanup_old_memories(self, days_threshold: int = 90, min_score: float = 0.1) -> int:
        """清理低分度的旧记忆"""
        return await self.memories.cleanup_old(days_threshold, min_score)

    # ========== Agent对话操作 ==========

    async def create_conversation(
        self,
        project_id: str,
        agent_name: str,
        agent_role: str,
        turn_id: int,
        role: str,
        content: str,
        tokens: int = 0
    ) -> None:
        """创建对话记录"""
        await self.conversations.create(
            project_id, agent_name, agent_role,
            turn_id, role, content, tokens
        )

    async def get_conversations(
        self,
        project_id: str,
        agent_name: str = None,
        limit: int = 50
    ) -> List[Dict]:
        """获取对话历史"""
        return await self.conversations.get(project_id, agent_name, limit)

    async def delete_project_conversations(self, project_id: str) -> None:
        """删除项目的对话历史"""
        await self.conversations.delete_by_project(project_id)

    # ========== Agent经验学习操作 ==========

    async def create_learning(
        self,
        agent_name: str,
        agent_role: str,
        learning_type: str,
        context_pattern: str,
        lesson: str,
        effectiveness_score: float = 0.0
    ) -> None:
        """创建经验学习"""
        await self.learnings.create(
            agent_name, agent_role, learning_type,
            context_pattern, lesson, effectiveness_score
        )

    async def get_learnings(
        self,
        agent_name: str = None,
        learning_type: str = None,
        limit: int = None
    ) -> List[Dict]:
        """获取经验学习"""
        return await self.learnings.get(agent_name, learning_type, limit)

    async def update_learning_usage(self, learning_id: int) -> None:
        """更新学习使用计数"""
        await self.learnings.update_usage(learning_id)

    # ========== 共享上下文操作 ==========

    async def create_shared_context(
        self,
        project_id: str,
        context_key: str,
        context_value: str,
        updated_by: str
    ) -> None:
        """创建共享上下文"""
        await self.shared_contexts.create(project_id, context_key, context_value, updated_by)

    async def get_shared_context(
        self,
        project_id: str,
        context_key: str = None
    ) -> List[Dict]:
        """获取共享上下文"""
        return await self.shared_contexts.get(project_id, context_key)

    async def update_shared_context(
        self,
        project_id: str,
        context_key: str,
        context_value: str,
        updated_by: str
    ) -> None:
        """更新共享上下文"""
        await self.shared_contexts.update(project_id, context_key, context_value, updated_by)

    async def delete_project_shared_contexts(self, project_id: str) -> None:
        """删除项目的共享上下文"""
        await self.shared_contexts.delete_by_project(project_id)

    # ========== 项目检查点操作（断点续传）==========

    async def create_checkpoint(
        self,
        project_id: str,
        checkpoint_name: str,
        completed_agents: list,
        current_agent_index: int,
        project_status: str,
        snapshot_data: dict = None
    ) -> None:
        """创建项目检查点"""
        await self.checkpoints.create(
            project_id, checkpoint_name, completed_agents,
            current_agent_index, project_status, snapshot_data
        )

    async def get_latest_checkpoint(self, project_id: str) -> Optional[Dict]:
        """获取最新的检查点"""
        return await self.checkpoints.get_latest(project_id)

    async def list_checkpoints(self, project_id: str) -> List[Dict]:
        """列出所有检查点"""
        return await self.checkpoints.list(project_id)

    async def delete_checkpoint(self, checkpoint_id: int) -> None:
        """删除检查点"""
        await self.checkpoints.delete(checkpoint_id)

    async def delete_project_checkpoints(self, project_id: str) -> None:
        """删除项目的所有检查点"""
        await self.checkpoints.delete_by_project(project_id)

    # ========== 会议操作 ==========

    async def create_meeting(
        self,
        project_id: str,
        meeting_id: str,
        topic: str,
        status: str,
        participants: List[str] = None,
        decisions: List[Dict] = None,
        summary: str = None
    ) -> None:
        """创建会议记录"""
        await self.meetings.create(
            project_id, meeting_id, topic, status,
            participants, decisions, summary
        )

    async def get_meeting_by_id(self, meeting_id: str) -> Optional[Dict]:
        """获取会议"""
        return await self.meetings.get_by_meeting_id(meeting_id)

    async def list_meetings(self, project_id: str, limit: int = 50) -> List[Dict]:
        """获取项目的会议列表"""
        return await self.meetings.list_by_project(project_id, limit)

    async def update_meeting_status(self, meeting_id: str, status: str) -> None:
        """更新会议状态"""
        await self.meetings.update_status(meeting_id, status)

    async def update_meeting_summary(self, meeting_id: str, summary: str) -> None:
        """更新会议总结"""
        await self.meetings.update_summary(meeting_id, summary)

    async def delete_meeting(self, meeting_id: str) -> None:
        """删除会议"""
        await self.meetings.delete_by_meeting_id(meeting_id)

    async def delete_project_meetings(self, project_id: str) -> None:
        """删除项目的所有会议"""
        await self.meetings.delete_by_project(project_id)

    # ========== 知识库操作 ==========

    async def create_knowledge_item(
        self,
        project_id: str,
        title: str,
        content: str,
        category: str,
        tags: list,
        created_by: str
    ) -> int:
        """创建知识项"""
        return await self.knowledge.create_item(
            project_id, title, content, category, tags, created_by
        )

    async def get_knowledge_item(self, item_id: int) -> Optional[Dict]:
        """获取知识项"""
        return await self.knowledge.get_item(item_id)

    async def search_knowledge(
        self,
        project_id: str,
        keyword: str = None,
        category: str = None,
        tags: list = None,
        limit: int = 20
    ) -> List[Dict]:
        """搜索知识"""
        return await self.knowledge.search_items(
            project_id, keyword, category, tags, limit
        )

    async def update_knowledge_item(
        self,
        item_id: int,
        title: str,
        content: str,
        category: str,
        tags: list,
        updated_by: str
    ) -> None:
        """更新知识项"""
        await self.knowledge.update_item(
            item_id, title, content, category, tags, updated_by
        )

    async def delete_knowledge_item(self, item_id: int) -> None:
        """删除知识项"""
        await self.knowledge.delete_item(item_id)

    async def get_knowledge_categories(self, project_id: str) -> List[str]:
        """获取知识分类"""
        return await self.knowledge.get_categories(project_id)

    async def get_knowledge_history(self, item_id: int) -> List[Dict]:
        """获取知识历史"""
        return await self.knowledge.get_history(item_id)

    # ========== 推荐系统操作 ==========

    async def recommend_knowledge(
        self,
        project_id: str,
        agent_name: str = None,
        context: str = None,
        task_type: str = None,
        limit: int = 5
    ) -> List[Dict]:
        """推荐相关知识"""
        return await self.recommendations.recommend_knowledge(
            project_id, agent_name, context, task_type, limit
        )

    async def recommend_memories(
        self,
        project_id: str,
        agent_name: str = None,
        context: str = None,
        task_type: str = None,
        limit: int = 5
    ) -> List[Dict]:
        """推荐相关记忆"""
        return await self.recommendations.recommend_memories(
            project_id, agent_name, context, task_type, limit
        )

    async def recommend_similar_projects(
        self,
        project_id: str,
        limit: int = 5
    ) -> List[Dict]:
        """推荐相似项目"""
        return await self.recommendations.recommend_similar_projects(
            project_id, limit
        )

    # ========== 协作系统操作 ==========

    async def share_resources(
        self,
        project_id: str,
        target_project_ids: List[str],
        share_type: str,
        items: List[int] = None,
        shared_by: str = ""
    ) -> int:
        """分享资源到其他项目"""
        return await self.collaboration.share_resources(
            project_id, target_project_ids, share_type, items, shared_by
        )

    async def get_shared_resources(
        self,
        project_id: str,
        share_type: str = None
    ) -> List[Dict]:
        """获取项目共享的资源"""
        return await self.collaboration.get_shared_resources(
            project_id, share_type
        )

    async def add_collaborators(
        self,
        project_id: str,
        collaborator_ids: List[str],
        permissions: List[str],
        added_by: str = ""
    ) -> int:
        """添加协作者"""
        return await self.collaboration.add_collaborators(
            project_id, collaborator_ids, permissions, added_by
        )

    async def get_collaborators(self, project_id: str) -> List[Dict]:
        """获取协作者列表"""
        return await self.collaboration.get_collaborators(project_id)

    async def remove_collaborator(self, project_id: str, user_id: str):
        """移除协作者"""
        await self.collaboration.remove_collaborator(project_id, user_id)

    # ========== 高级搜索操作 ==========

    async def advanced_search(
        self,
        keyword: str,
        search_type: str = "all",
        project_id: str = None,
        filters: dict = None,
        limit: int = 20
    ) -> List[Dict]:
        """执行高级搜索"""
        return await self.search.advanced_search(
            keyword, search_type, project_id, filters, limit
        )

    async def get_search_suggestions(self, keyword: str, limit: int = 10) -> List[str]:
        """获取搜索建议"""
        return await self.search.get_search_suggestions(keyword, limit)

    async def get_search_history(self, user_id: str, limit: int = 20) -> List[Dict]:
        """获取搜索历史"""
        return await self.search.get_search_history(user_id, limit)

    async def save_search_history(
        self,
        user_id: str,
        keyword: str,
        search_type: str,
        result_count: int
    ):
        """保存搜索历史"""
        await self.search.save_search_history(
            user_id, keyword, search_type, result_count
        )

    async def clear_search_history(self, user_id: str):
        """清除搜索历史"""
        await self.search.clear_search_history(user_id)

    # ========== 性能监控操作 ==========

    async def collect_performance_metrics(self) -> dict:
        """收集性能指标"""
        return await self.performance.collect_metrics()

    async def get_performance_metrics(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[Dict]:
        """获取性能指标"""
        return await self.performance.get_performance_metrics(start_time, end_time)

    async def get_performance_summary(self) -> Dict:
        """获取性能摘要"""
        return await self.performance.get_performance_summary()

    async def get_performance_alerts(self, limit: int = 20) -> List[Dict]:
        """获取性能告警"""
        return await self.performance.get_performance_alerts(limit)

    async def create_performance_alert(
        self,
        alert_type: str,
        severity: str,
        message: str,
        metric_value: float = None,
        threshold_value: float = None
    ):
        """创建性能告警"""
        await self.performance.create_alert(
            alert_type, severity, message, metric_value, threshold_value
        )

    async def clear_performance_alerts(self):
        """清除性能告警"""
        await self.performance.clear_performance_alerts()

    # ========== 安全增强操作 ==========

    async def log_security_event(
        self,
        event_type: str,
        severity: str,
        description: str,
        user_id: str = None,
        ip_address: str = None,
        metadata: dict = None
    ):
        """记录安全事件"""
        await self.security.log_security_event(
            event_type, severity, description, user_id, ip_address, metadata
        )

    async def get_security_events(
        self,
        start_time: datetime,
        end_time: datetime,
        severity: str = None,
        limit: int = 50
    ) -> List[Dict]:
        """获取安全事件"""
        return await self.security.get_security_events(
            start_time, end_time, severity, limit
        )

    async def get_security_summary(self) -> Dict:
        """获取安全摘要"""
        return await self.security.get_security_summary()

    async def get_access_control(self, project_id: str) -> Optional[Dict]:
        """获取项目访问控制"""
        return await self.security.get_access_control(project_id)

    async def set_access_control(
        self,
        project_id: str,
        access_level: str,
        allowed_users: List[str],
        updated_by: str
    ):
        """设置项目访问控制"""
        await self.security.set_access_control(
            project_id, access_level, allowed_users, updated_by
        )

    async def check_access(
        self,
        project_id: str,
        user_id: str
    ) -> bool:
        """检查用户是否有项目访问权限"""
        return await self.security.check_access(project_id, user_id)


# 创建全局数据库实例（单例）
_db_instance = None

def get_db():
    """获取数据库单例"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance

# 创建全局数据库实例（不初始化）
db = get_db()

