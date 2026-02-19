"""
角色基类
定义所有 AI Agent 的基础功能
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
import asyncio
import logging
from datetime import datetime
from .agent_registry import AgentMessage
from .meeting_manager import get_meeting_manager, AgendaItem
from .conversation_manager import get_conversation_manager, MessageRole, ConversationState

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent 基类"""

    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.status = "idle"
        self.current_task = None
        self.progress = 0.0

        # 记忆相关
        self.memories: List[Dict] = []
        self.conversation_history: List[Dict] = []
        self.current_project_id: Optional[str] = None
        self.db = None

        # 通信相关
        self.message_queue: Optional[asyncio.Queue] = None
        self.registry = None

        # 任务历史记录（用于会议报告）
        self.task_history: List[Dict] = []

    @abstractmethod
    async def work(self, requirement: str, update_callback):
        """执行任务 - 子类必须实现"""
        pass

    async def _update_progress(self, update_callback, task_name: str, progress: float):
        """更新进度的辅助方法"""
        self.current_task = task_name
        self.progress = progress

        # 记录到任务历史
        self.task_history.append({
            "task_name": task_name,
            "progress": progress,
            "timestamp": datetime.now().isoformat()
        })

        await update_callback({
            "type": "agent_update",
            "agent_name": self.name,
            "agent_role": self.role,
            "status": "working",
            "current_task": task_name,
            "progress": progress
        })

    async def _mark_completed(self, update_callback):
        """标记为完成"""
        self.status = "completed"
        await update_callback({
            "type": "agent_update",
            "agent_name": self.name,
            "agent_role": self.role,
            "status": "completed",
            "progress": 1.0
        })

        # 自动学习：从任务历史中提取经验
        await self._auto_learn_from_history()

    # ========== 记忆管理方法 ==========

    async def remember(
        self,
        memory_type: str,
        key: str,
        value: str,
        importance: int = 5,
        project_id: str = None
    ) -> None:
        """存储记忆"""
        pid = project_id or self.current_project_id
        logger.info(f"[记忆调试] {self.name}.remember() 被调用: pid={pid}, self.db={self.db is not None}, memory_type={memory_type}, key={key}")
        
        if not pid or not self.db:
            self.memories.append({
                "memory_type": memory_type,
                "memory_key": key,
                "memory_value": value,
                "importance": importance,
                "created_at": datetime.now().isoformat()
            })
            logger.info(f"[记忆调试] {self.name} 记忆保存到内存列表（pid 或 db 为空）")
            return

        logger.info(f"[记忆] {self.name} 正在保存记忆到数据库: {memory_type}/{key} (project_id={pid})")
        await self.db.create_memory(
            project_id=pid,
            agent_name=self.name,
            agent_role=self.role,
            memory_type=memory_type,
            memory_key=key,
            memory_value=value,
            importance=importance
        )

    async def recall(
        self,
        memory_type: str = None,
        key: str = None,
        limit: int = 10,
        project_id: str = None
    ) -> List[Dict]:
        """检索记忆"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            memories = await self.db.get_memories(
                project_id=pid,
                agent_name=self.name,
                memory_type=memory_type,
                memory_key=key,
                limit=limit
            )
            for mem in memories:
                await self.db.update_memory_access(mem['id'])
            return memories

        result = self.memories
        if memory_type:
            result = [m for m in result if m['memory_type'] == memory_type]
        if key:
            result = [m for m in result if m['memory_key'] == key]

        result.sort(key=lambda x: x['importance'], reverse=True)
        return result[:limit]

    async def record_conversation(
        self,
        turn_id: int,
        role: str,
        content: str,
        tokens: int = 0,
        project_id: str = None
    ) -> None:
        """记录对话"""
        pid = project_id or self.current_project_id

        self.conversation_history.append({
            "turn_id": turn_id,
            "role": role,
            "content": content,
            "tokens": tokens,
            "created_at": datetime.now().isoformat()
        })

        logger.info(f"[对话调试] {self.name}.record_conversation() 被调用: pid={pid}, self.db={self.db is not None}, turn_id={turn_id}, role={role}")
        
        if pid and self.db:
            logger.info(f"[对话] {self.name} 正在保存对话到数据库: turn_id={turn_id}, role={role} (project_id={pid})")
            await self.db.create_conversation(
                project_id=pid,
                agent_name=self.name,
                agent_role=self.role,
                turn_id=turn_id,
                role=role,
                content=content,
                tokens=tokens
            )
        else:
            logger.info(f"[对话调试] {self.name} 对话只保存到内存（pid 或 db 为空）")

    async def get_conversation_context(
        self,
        project_id: str = None,
        max_turns: int = 10
    ) -> str:
        """获取对话上下文"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            conversations = await self.db.get_conversations(
                project_id=pid,
                agent_name=self.name,
                limit=max_turns
            )
        else:
            conversations = self.conversation_history[-max_turns:]

        if not conversations:
            return ""

        context_lines = []
        for conv in conversations:
            role_display = {
                "user": "用户",
                "assistant": f"{self.name}",
                "system": "系统"
            }.get(conv["role"], conv["role"])
            context_lines.append(f"{role_display}: {conv['content']}")

        return "\n".join(context_lines)

    async def reflect(
        self,
        project_id: str = None
    ) -> Dict[str, Any]:
        """反思总结经验"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            memories = await self.db.get_memories(project_id=pid, agent_name=self.name)
            conversations = await self.db.get_conversations(project_id=pid, agent_name=self.name)
        else:
            memories = self.memories
            conversations = self.conversation_history

        result = {
            "agent_name": self.name,
            "total_memories": len(memories),
            "total_conversations": len(conversations),
            "memory_types": {},
            "summary": ""
        }

        for mem in memories:
            mem_type = mem.get("memory_type", "unknown")
            result["memory_types"][mem_type] = result["memory_types"].get(mem_type, 0) + 1

        if memories:
            result["summary"] = f"{self.name}在本项目中积累了{len(memories)}条记忆，包括{', '.join(result['memory_types'].keys())}。"

        return result

    async def learn_from_success(
        self,
        context: str,
        lesson: str,
        effectiveness: float = 0.8,
        project_id: str = None
    ) -> None:
        """从成功中学习"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            await self.db.create_learning(
                agent_name=self.name,
                agent_role=self.role,
                learning_type="success_pattern",
                context_pattern=context,
                lesson=lesson,
                effectiveness_score=effectiveness
            )

    async def learn_from_failure(
        self,
        context: str,
        lesson: str,
        project_id: str = None
    ) -> None:
        """从失败中学习"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            await self.db.create_learning(
                agent_name=self.name,
                agent_role=self.role,
                learning_type="error_avoidance",
                context_pattern=context,
                lesson=lesson,
                effectiveness_score=0.9
            )

    async def apply_learnings(
        self,
        current_context: str,
        project_id: str = None,
        limit: int = 5
    ) -> List[str]:
        """应用已学经验"""
        pid = project_id or self.current_project_id

        if pid and self.db:
            learnings = await self.db.get_learnings(
                agent_name=self.name,
                limit=limit
            )

            for learning in learnings:
                await self.db.update_learning_usage(learning['id'])

            return [l['lesson'] for l in learnings]

        return []

    async def _auto_learn_from_history(self):
        """从任务历史中自动提取经验学习"""
        if not self.task_history or len(self.task_history) < 2:
            return

        # 获取最后两个任务，分析任务完成情况
        last_task = self.task_history[-1]
        second_last_task = self.task_history[-2] if len(self.task_history) > 1 else None

        # 如果任务进度为 1.0，认为任务成功完成
        if last_task.get('progress', 0) >= 1.0:
            # 提取成功的模式
            context = f"任务: {last_task.get('task_name', '')}"
            lesson = f"成功完成了{last_task.get('task_name', '')}任务，进度达到{last_task.get('progress', 0)*100}%"

            # 如果有前置任务，也包含在上下文中
            if second_last_task:
                context += f"，前置任务: {second_last_task.get('task_name', '')}"

            await self.learn_from_success(
                context=context,
                lesson=lesson,
                effectiveness=0.8
            )
        else:
            # 任务未完成，记录为需要避免的错误
            context = f"未完成任务: {last_task.get('task_name', '')}"
            lesson = f"任务{last_task.get('task_name', '')}未完成，进度仅达到{last_task.get('progress', 0)*100}%"

            await self.learn_from_failure(
                context=context,
                lesson=lesson
            )

    # ========== 共享上下文方法 ==========

    async def get_shared_context(
        self,
        project_id: str = None,
        key: str = None
    ) -> List[Dict]:
        """获取共享上下文"""
        pid = project_id or self.current_project_id
        if not pid or not self.db:
            return []
        return await self.db.get_shared_context(project_id, key)

    async def update_shared_context(
        self,
        project_id: str = None,
        key: str = None,
        value: str = None
    ) -> None:
        """更新共享上下文"""
        pid = project_id or self.current_project_id
        if not pid or not self.db or not key or not value:
            return
        await self.db.update_shared_context(
            project_id=pid,
            context_key=key,
            context_value=value,
            updated_by=self.name
        )

    # ========== 构建增强Prompt的方法 ==========

    async def build_enhanced_prompt(
        self,
        base_requirement: str,
        project_id: str = None,
        include_memories: bool = True,
        include_learnings: bool = True,
        include_shared_context: bool = True
    ) -> str:
        """构建包含记忆和经验的增强Prompt"""
        sections = []

        # 1. 添加共享上下文
        if include_shared_context:
            shared_contexts = await self.get_shared_context(project_id)
            if shared_contexts:
                context_lines = ["### 项目共享上下文:"]
                for ctx in shared_contexts:
                    context_lines.append(f"- {ctx['context_key']}: {ctx['context_value'][:100]}...")
                sections.append("\n".join(context_lines))

        # 2. 添加历史经验
        if include_learnings:
            learnings = await self.apply_learnings(base_requirement, project_id, limit=3)
            if learnings:
                sections.append("### 历史经验:")
                for learning in learnings:
                    sections.append(f"- {learning}")

        # 3. 添加相关记忆
        if include_memories:
            memories = await self.recall(
                memory_type="context",
                limit=5,
                project_id=project_id
            )
            if memories:
                context_lines = ["### 相关记忆:"]
                for mem in memories:
                    context_lines.append(f"- {mem['memory_key']}: {mem['memory_value'][:80]}...")
                sections.append("\n".join(context_lines))

        # 4. 添加当前任务
        sections.append("### 当前任务:")
        sections.append(base_requirement)

        return "\n\n".join(sections)

    # ========== Agent通信方法 ==========

    def set_registry(self, registry):
        """设置Agent注册表"""
        self.registry = registry
        self.message_queue = asyncio.Queue()

    def register_self(self):
        """注册自己到注册表"""
        if self.registry:
            self.registry.register(self)

    async def send_message(
        self,
        receiver_name: str,
        message_type: str,
        content: dict
    ):
        """发送消息给其他Agent"""
        if not self.registry:
            return

        receiver = self.registry.get_agent(receiver_name)
        if not receiver:
            print(f"[{self.name}] Agent {receiver_name} not found")
            return

        message = AgentMessage(
            sender=self.name,
            receiver=receiver_name,
            message_type=message_type,
            content=content
        )

        await receiver.receive_message(message)
        print(f"[{self.name}] 发送消息到 {receiver_name}: {message_type}")

    async def receive_message(self, message):
        """接收消息（放入队列）"""
        if self.message_queue:
            await self.message_queue.put(message)

    async def process_messages(self):
        """处理消息队列"""
        if not self.message_queue:
            return

        while not self.message_queue.empty():
            message = await self.message_queue.get()
            await self.handle_agent_message(message)

    async def handle_agent_message(self, message):
        """处理Agent消息（子类可覆盖）"""
        print(f"[{self.name}] 收到消息 from {message.sender}: {message.message_type}")
        await self.remember(
            memory_type="communication",
            key=f"msg_{message.sender}",
            value=str(message.content),
            importance=3,
            project_id=self.current_project_id
        )

    # ========== 通用设置方法 ==========

    def set_database(self, db) -> None:
        """设置数据库连接"""
        self.db = db

    def set_project_id(self, project_id: str) -> None:
        """设置当前项目ID"""
        self.current_project_id = project_id

    # ========== 会议管理方法 ==========

    async def request_meeting(
        self,
        topic: str,
        participants: List[str],
        agenda: List[AgendaItem],
        delay_seconds: int = 0,
        project_phase: str = None,
        skip_interval_check: bool = False
    ) -> str:
        """请求召开会议（增强版：支持项目阶段感知）"""
        meeting_manager = get_meeting_manager()

        # 如果没有指定主题，根据项目阶段生成智能主题
        if not topic and project_phase:
            topic = self._generate_meeting_topic(project_phase)

        meeting_id = meeting_manager.schedule_meeting(
            topic=topic,
            participants=participants,
            agenda=agenda,
            delay_seconds=delay_seconds,
            skip_interval_check=skip_interval_check
        )

        # 记录会议请求到记忆
        await self.remember(
            memory_type="communication",
            key=f"meeting_requested_{meeting_id}",
            value=f"发起会议: {topic}, 参与者: {', '.join(participants)}",
            importance=6
        )

        print(f"[{self.name}] 请求召开会议: {topic}")
        return meeting_id

    def _generate_meeting_topic(self, project_phase: str) -> str:
        """根据项目阶段生成会议主题"""
        phase_topics = {
            "requirement": "需求确认与对齐会议",
            "architecture": "技术架构评审会议",
            "development": "开发进度同步会议",
            "review": "代码审查与质量会议",
            "completion": "项目总结会议"
        }
        return phase_topics.get(project_phase, "项目协作会议")

    async def join_meeting(self, meeting_id: str):
        """加入会议"""
        meeting_manager = get_meeting_manager()
        await meeting_manager.add_participant(meeting_id, self.name)
        print(f"[{self.name}] 加入会议: {meeting_id}")

    async def report_conflict(
        self,
        meeting_id: str,
        conflict_type: str,
        description: str,
        involved_agents: List[str]
    ) -> Optional[Dict]:
        """报告冲突"""
        meeting_manager = get_meeting_manager()
        conflict = await meeting_manager.report_conflict(
            meeting_id=meeting_id,
            conflict_type=conflict_type,
            description=description,
            involved_agents=involved_agents,
            reporter=self.name
        )
        return conflict

    async def propose_decision(
        self,
        meeting_id: str,
        decision_type: str,
        description: str,
        requires_consensus: bool = False
    ) -> bool:
        """提出决策"""
        meeting_manager = get_meeting_manager()
        success = await meeting_manager.make_decision(
            meeting_id=meeting_id,
            decision_type=decision_type,
            description=description,
            proposed_by=self.name,
            requires_consensus=requires_consensus
        )
        if success:
            print(f"[{self.name}] 提出决策: {description}")
        return success

    async def sync_meeting_status(self, meeting_id: str):
        """在会议中同步状态（增强版：包含详细任务历史和工作报告）"""
        meeting_manager = get_meeting_manager()

        # 准备状态报告
        status_report = {
            "current_task": self.current_task,
            "status": self.status,
            "progress": self.progress,
            "recent_tasks": self.task_history[-5:] if self.task_history else [],  # 最近5个任务
            "completed_count": len([t for t in self.task_history if t["progress"] >= 1.0]),
            "insights": await self._prepare_meeting_insights(),
            "work_summary": await self._prepare_work_summary()  # 新增：工作总结
        }

        await meeting_manager.sync_status(
            meeting_id=meeting_id,
            agent_name=self.name,
            status=status_report
        )

    async def _prepare_work_summary(self) -> str:
        """生成工作总结"""
        if not self.task_history:
            return f"{self.name} 尚未开始工作"

        # 统计任务完成情况
        total = len(self.task_history)
        completed = len([t for t in self.task_history if t.get('progress', 0) >= 1.0])
        in_progress = len([t for t in self.task_history if 0 < t.get('progress', 0) < 1.0])
        failed = len([t for t in self.task_history if t.get('status') == 'failed'])

        # 生成总结
        summary_parts = []
        summary_parts.append(f"总任务: {total}")
        summary_parts.append(f"已完成: {completed}")
        if in_progress > 0:
            summary_parts.append(f"进行中: {in_progress}")
        if failed > 0:
            summary_parts.append(f"失败: {failed}")

        return f"📈 {self.name}工作总结: {', '.join(summary_parts)}"

    async def _prepare_meeting_insights(self) -> List[str]:
        """准备会议发言要点（增强版：更具体的工作报告）"""
        insights = []

        # 1. 基于实际工作状态生成具体报告
        if self.task_history and len(self.task_history) > 0:
            # 获取最近完成的任务
            recent_completed = [t for t in self.task_history[-3:] if t.get('progress', 0) >= 1.0]
            if recent_completed:
                last_task = recent_completed[-1]
                insights.append(f"✅ 最近完成: {last_task.get('task', '任务')}")

            # 获取当前进行中的任务
            current = [t for t in self.task_history[-3:] if 0 < t.get('progress', 0) < 1.0]
            if current:
                cur_task = current[-1]
                progress_pct = int(cur_task.get('progress', 0) * 100)
                insights.append(f"🔄 当前任务: {cur_task.get('task', '任务')} - 进度 {progress_pct}%")

            # 统计工作量
            total_completed = len([t for t in self.task_history if t.get('progress', 0) >= 1.0])
            insights.append(f"📊 累计完成: {total_completed} 个任务")

        # 2. 根据角色准备具体的工作重点
        role_insight = await self._prepare_role_specific_insight()
        if role_insight:
            insights.append(role_insight)

        # 3. 根据进度提供后续计划
        if self.progress < 0.3:
            insights.append("🎯 下一步计划: 完成{role}前期准备工作".format(role=self.role))
        elif self.progress < 0.7:
            insights.append("🎯 下一步计划: 推进{role}核心任务".format(role=self.role))
        elif self.progress < 1.0:
            insights.append("🎯 下一步计划: 完成剩余{role}工作".format(role=self.role))
        else:
            insights.append("✨ 工作已完成，准备参与项目验收")

        # 4. 确保至少有内容
        if not insights:
            insights.append(f"{self.name}: 已加入会议，准备汇报工作")

        return insights

    async def _prepare_role_specific_insight(self) -> Optional[str]:
        """根据角色生成具体的角色发言"""
        # 尝试从记忆中获取工作内容
        try:
            memories = await self.recall(limit=2)
            if memories:
                memory_keys = [m.get('memory_key', '') for m in memories]
                return f"📋 {self.role}重点工作: {', '.join(memory_keys[:2])}"
        except:
            pass

        # 根据角色生成默认的具体发言
        role_tasks = {
            "产品经理": {
                "工作": "需求分析和用户故事编写",
                "交付物": "PRD文档、用户故事清单",
                "当前": "正在分析用户需求，确保产品功能符合预期"
            },
            "架构师": {
                "工作": "技术架构设计和组件规划",
                "交付物": "架构设计文档、技术选型方案",
                "当前": "设计系统架构，确保技术方案的可扩展性"
            },
            "工程师": {
                "工作": "代码实现和单元测试",
                "交付物": "源代码、测试用例",
                "当前": f"实现功能模块{' (进度: {}%)'.format(int(self.progress*100)) if self.progress > 0 else ''}"
            },
            "项目经理": {
                "工作": "项目协调和进度跟踪",
                "交付物": "项目进度报告、风险评估",
                "当前": "协调团队资源，确保项目按时交付"
            },
            "代码审查专员": {
                "工作": "代码审查和质量把控",
                "交付物": "代码审查报告、改进建议",
                "当前": "关注代码质量，确保符合编码规范"
            }
        }

        role_info = role_tasks.get(self.role)
        if role_info:
            return f"💼 {self.role}职责: {role_info['工作']}"
        return None

    async def complete_meeting(self, meeting_id: str, summary: str):
        """完成会议（增强版：持久化会议结果）"""
        meeting_manager = get_meeting_manager()

        # 获取会议记录
        meeting = meeting_manager.get_meeting(meeting_id)
        if meeting:
            # 保存会议决策到记忆
            for decision in meeting.decisions:
                await self.remember(
                    memory_type="meeting",
                    key=f"decision_{meeting_id}",
                    value=f"会议决策: {decision.get('description', '')}",
                    importance=8
                )

            # 保存会议冲突及解决方案
            for conflict in meeting.conflicts:
                resolution = conflict.get("resolution")
                if resolution:
                    await self.remember(
                        memory_type="learning",
                        key=f"conflict_resolved_{meeting_id}",
                        value=f"冲突解决: {resolution}",
                        importance=7
                    )

            # 保存会议总结到共享上下文（如果有数据库）
            if self.db and self.current_project_id:
                await self.db.update_shared_context(
                    project_id=self.current_project_id,
                    context_key=f"meeting_summary_{meeting_id}",
                    context_value=summary,
                    updated_by=self.name
                )

        await meeting_manager.complete_meeting(meeting_id, summary)
        print(f"[{self.name}] 完成会议: {meeting_id}")

    # ========== 多轮对话方法 ==========

    async def start_conversation(
        self,
        project_id: str,
        user_id: str
    ) -> str:
        """开始新的对话会话"""
        conv_manager = get_conversation_manager()
        session_id = conv_manager.create_session(
            project_id=project_id,
            user_id=user_id,
            agent_name=self.name
        )
        print(f"[{self.name}] 开始对话会话: {session_id}")
        return session_id

    async def send_message(
        self,
        session_id: str,
        content: str,
        metadata: Dict = None
    ) -> Optional[Dict]:
        """发送消息到对话会话"""
        conv_manager = get_conversation_manager()
        message = await conv_manager.add_message(
            session_id=session_id,
            role=MessageRole.AGENT,
            content=content,
            agent_name=self.name,
            metadata=metadata
        )
        return message.to_dict() if message else None

    async def receive_user_message(
        self,
        session_id: str,
        content: str
    ) -> Optional[Dict]:
        """接收用户消息"""
        conv_manager = get_conversation_manager()
        message = await conv_manager.add_message(
            session_id=session_id,
            role=MessageRole.USER,
            content=content
        )
        return message.to_dict() if message else None

    async def optimize_response(
        self,
        session_id: str,
        feedback: str,
        optimization_callback: Optional[Callable] = None
    ) -> Optional[Dict]:
        """根据反馈优化响应"""
        conv_manager = get_conversation_manager()
        result = await conv_manager.optimize_response(
            session_id=session_id,
            feedback=feedback,
            optimization_callback=optimization_callback
        )
        return result

    async def get_conversation_context(
        self,
        session_id: str,
        max_messages: int = 10
    ) -> List[Dict]:
        """获取对话上下文"""
        conv_manager = get_conversation_manager()
        return await conv_manager.get_conversation_context(
            session_id=session_id,
            max_messages=max_messages
        )

    async def complete_conversation(
        self,
        session_id: str,
        summary: str = ""
    ) -> bool:
        """完成对话会话"""
        conv_manager = get_conversation_manager()
        success = await conv_manager.complete_session(
            session_id=session_id,
            summary=summary
        )
        if success:
            print(f"[{self.name}] 完成对话会话: {session_id}")
        return success

    async def cancel_conversation(
        self,
        session_id: str,
        reason: str = ""
    ) -> bool:
        """取消对话会话"""
        conv_manager = get_conversation_manager()
        success = await conv_manager.cancel_session(
            session_id=session_id,
            reason=reason
        )
        if success:
            print(f"[{self.name}] 取消对话会话: {session_id} - {reason}")
        return success

    async def load_memories(self, project_id: str = None) -> None:
        """加载项目的记忆"""
        pid = project_id or self.current_project_id
        if pid and self.db:
            self.memories = await self.db.get_memories(project_id=pid, agent_name=self.name)

    async def save_memories(self, project_id: str = None) -> None:
        """保存当前记忆到数据库"""
        pid = project_id or self.current_project_id
        if pid and self.db:
            saved_count = 0
            for mem in self.memories:
                if 'id' not in mem:
                    await self.db.create_memory(
                        project_id=pid,
                        agent_name=self.name,
                        agent_role=self.role,
                        memory_type=mem['memory_type'],
                        memory_key=mem['memory_key'],
                        memory_value=mem['memory_value'],
                        importance=mem.get('importance', 5)
                    )
                    saved_count += 1
            
            # 记录保存记忆的审计日志
            if saved_count > 0 and self.db:
                await self.db.create_audit_log(
                    user_id=None,
                    action="save_memories",
                    resource_type="memory",
                    resource_id=self.name,
                    details=json.dumps({
                        "project_id": pid,
                        "agent_name": self.name,
                        "saved_count": saved_count
                    }),
                    status="success"
                )
