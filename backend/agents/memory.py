"""
Agent记忆管理模块
提供记忆的存储、检索、学习和反思功能
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum


class MemoryType(Enum):
    """记忆类型枚举"""
    CONTEXT = "context"           # 上下文记忆
    EXPERIENCE = "experience"     # 经验记忆
    DECISION = "decision"         # 决策记忆
    PREFERENCE = "preference"     # 偏好记忆


class LearningType(Enum):
    """学习类型枚举"""
    SUCCESS_PATTERN = "success_pattern"      # 成功模式
    ERROR_AVOIDANCE = "error_avoidance"      # 错误避免
    BEST_PRACTICE = "best_practice"          # 最佳实践


class Memory:
    """记忆项"""
    def __init__(
        self,
        memory_type: str,
        key: str,
        value: str,
        importance: int = 5,
        project_id: str = None
    ):
        self.memory_type = memory_type
        self.key = key
        self.value = value
        self.importance = importance
        self.project_id = project_id
        self.access_count = 0
        self.last_accessed = datetime.now()
        self.created_at = datetime.now()

    def to_dict(self) -> Dict:
        return {
            "memory_type": self.memory_type,
            "memory_key": self.key,
            "memory_value": self.value,
            "importance": self.importance,
            "project_id": self.project_id,
            "access_count": self.access_count,
            "last_accessed": self.last_accessed.isoformat(),
            "created_at": self.created_at.isoformat()
        }

    def access(self):
        """访问记忆"""
        self.access_count += 1
        self.last_accessed = datetime.now()


class Learning:
    """学习项"""
    def __init__(
        self,
        agent_name: str,
        agent_role: str,
        learning_type: str,
        context_pattern: str,
        lesson: str,
        effectiveness_score: float = 0.0
    ):
        self.agent_name = agent_name
        self.agent_role = agent_role
        self.learning_type = learning_type
        self.context_pattern = context_pattern
        self.lesson = lesson
        self.effectiveness_score = effectiveness_score
        self.usage_count = 0
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def to_dict(self) -> Dict:
        return {
            "agent_name": self.agent_name,
            "agent_role": self.agent_role,
            "learning_type": self.learning_type,
            "context_pattern": self.context_pattern,
            "lesson": self.lesson,
            "effectiveness_score": self.effectiveness_score,
            "usage_count": self.usage_count,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }

    def use(self):
        """使用学习"""
        self.usage_count += 1
        self.updated_at = datetime.now()


class MemoryManager:
    """记忆管理器"""

    def __init__(self, db=None):
        self.db = db
        self.in_memory_memories: Dict[str, List[Memory]] = {}  # {project_id: [Memory]}
        self.learnings: Dict[str, List[Learning]] = {}  # {agent_name: [Learning]}

    def set_database(self, db):
        """设置数据库连接"""
        self.db = db

    def add_memory(self, memory: Memory, project_id: str = None) -> None:
        """添加记忆到内存"""
        pid = project_id or memory.project_id
        if pid not in self.in_memory_memories:
            self.in_memory_memories[pid] = []
        self.in_memory_memories[pid].append(memory)

    def get_memories(
        self,
        project_id: str,
        memory_type: str = None,
        key: str = None,
        limit: int = 10
    ) -> List[Dict]:
        """从内存获取记忆"""
        if project_id not in self.in_memory_memories:
            return []

        memories = self.in_memory_memories[project_id]

        if memory_type:
            memories = [m for m in memories if m.memory_type == memory_type]
        if key:
            memories = [m for m in memories if m.key == key]

        # 按重要性排序
        memories.sort(key=lambda x: x.importance, reverse=True)

        # 更新访问计数
        for mem in memories[:limit]:
            mem.access()

        return [m.to_dict() for m in memories[:limit]]

    def add_learning(self, learning: Learning) -> None:
        """添加学习"""
        agent_name = learning.agent_name
        if agent_name not in self.learnings:
            self.learnings[agent_name] = []
        self.learnings[agent_name].append(learning)

    def get_learnings(
        self,
        agent_name: str,
        learning_type: str = None,
        limit: int = 10
    ) -> List[Dict]:
        """获取学习"""
        if agent_name not in self.learnings:
            return []

        learnings = self.learnings[agent_name]

        if learning_type:
            learnings = [l for l in learnings if l.learning_type == learning_type]

        # 按有效性排序
        learnings.sort(key=lambda x: x.effectiveness_score, reverse=True)

        # 更新使用计数
        for learn in learnings[:limit]:
            learn.use()

        return [l.to_dict() for l in learnings[:limit]]

    def consolidate_memories(self, project_id: str, similarity_threshold: float = 0.8) -> None:
        """合并相似记忆"""
        if project_id not in self.in_memory_memories:
            return

        memories = self.in_memory_memories[project_id]
        consolidated = []
        seen_keys = set()

        for mem in memories:
            # 简单的基于键的去重
            if mem.key not in seen_keys:
                consolidated.append(mem)
                seen_keys.add(mem.key)

        self.in_memory_memories[project_id] = consolidated

    def cleanup_old_memories(
        self,
        project_id: str,
        days: int = 30,
        min_importance: int = 5
    ) -> None:
        """清理旧记忆"""
        if project_id not in self.in_memory_memories:
            return

        cutoff_date = datetime.now() - timedelta(days=days)
        memories = self.in_memory_memories[project_id]

        # 保留重要或新的记忆
        self.in_memory_memories[project_id] = [
            m for m in memories
            if m.importance >= min_importance or m.last_accessed > cutoff_date
        ]

    def generate_memory_summary(self, project_id: str) -> str:
        """生成记忆摘要"""
        if project_id not in self.in_memory_memories:
            return ""

        memories = self.in_memory_memories[project_id]

        # 按类型分组
        by_type = {}
        for mem in memories:
            if mem.memory_type not in by_type:
                by_type[mem.memory_type] = []
            by_type[mem.memory_type].append(mem)

        # 生成摘要
        summary_lines = []
        for mem_type, mems in by_type.items():
            summary_lines.append(f"{mem_type}: {len(mems)}条")

            # 添加最重要的记忆
            top_memories = sorted(mems, key=lambda x: x.importance, reverse=True)[:3]
            for mem in top_memories:
                summary_lines.append(f"  - {mem.key}: {mem.value[:50]}...")

        return "\n".join(summary_lines)

    def sync_to_database(self, project_id: str) -> None:
        """将内存中的记忆同步到数据库"""
        if not self.db or project_id not in self.in_memory_memories:
            return

        for mem in self.in_memory_memories[project_id]:
            self.db.create_memory(
                project_id=project_id,
                agent_name="unknown",  # 需要从上下文中获取
                agent_role="unknown",
                memory_type=mem.memory_type,
                memory_key=mem.key,
                memory_value=mem.value,
                importance=mem.importance
            )


class MemoryPromptBuilder:
    """记忆提示构建器"""

    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager

    def build_context_prompt(
        self,
        project_id: str,
        current_task: str,
        max_memories: int = 5
    ) -> str:
        """构建包含记忆的上下文提示"""
        memories = self.memory_manager.get_memories(
            project_id=project_id,
            memory_type=MemoryType.CONTEXT.value,
            limit=max_memories
        )

        if not memories:
            return ""

        context_lines = ["### 相关记忆和上下文:"]
        for mem in memories:
            context_lines.append(f"- {mem['memory_key']}: {mem['memory_value']}")

        return "\n".join(context_lines)

    def build_experience_prompt(
        self,
        agent_name: str,
        current_context: str,
        max_learnings: int = 3
    ) -> str:
        """构建包含经验的提示"""
        learnings = self.memory_manager.get_learnings(
            agent_name=agent_name,
            limit=max_learnings
        )

        if not learnings:
            return ""

        context_lines = ["### 历史经验:"]
        for learn in learnings:
            context_lines.append(f"- {learn['lesson']}")

        return "\n".join(context_lines)

    def build_full_prompt(
        self,
        project_id: str,
        agent_name: str,
        base_prompt: str,
        include_context: bool = True,
        include_experience: bool = True
    ) -> str:
        """构建完整的增强提示"""
        sections = []

        if include_context:
            context = self.build_context_prompt(project_id, "", 5)
            if context:
                sections.append(context)

        if include_experience:
            experience = self.build_experience_prompt(agent_name, "", 3)
            if experience:
                sections.append(experience)

        sections.append("### 当前任务:")
        sections.append(base_prompt)

        return "\n\n".join(sections)
