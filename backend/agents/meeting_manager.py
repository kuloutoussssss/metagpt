"""
虚拟协商会议管理模块
实现Agent间的协商会议机制
"""
from typing import List, Dict, Optional, Callable
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import asyncio


class MeetingStatus(Enum):
    """会议状态"""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class AgendaItem(Enum):
    """会议议程项"""
    STATUS_SYNC = "status_sync"  # 状态同步
    CONFLICT_RESOLUTION = "conflict_resolution"  # 冲突解决
    DECISION_MAKING = "decision_making"  # 决策制定
    EXPERIENCE_SHARING = "experience_sharing"  # 经验分享


@dataclass
class MeetingRecord:
    """会议记录"""
    meeting_id: str
    topic: str
    status: MeetingStatus
    participants: List[str]
    agenda: List[AgendaItem]
    start_time: datetime
    end_time: Optional[datetime]
    decisions: List[Dict]
    conflicts: List[Dict]
    notes: List[str]
    action_items: List[Dict]  # 新增：行动项

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "meeting_id": self.meeting_id,
            "topic": self.topic,
            "status": self.status.value,
            "participants": self.participants,
            "agenda": [item.value for item in self.agenda],
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "decisions": self.decisions,
            "conflicts": self.conflicts,
            "notes": self.notes,
            "action_items": self.action_items
        }


class MeetingManager:
    """会议管理器"""

    def __init__(self):
        self.active_meetings: Dict[str, MeetingRecord] = {}
        self.meeting_history: List[MeetingRecord] = []
        self.conflict_rules = {
            "priority_order": ["张明", "李华", "王伟", "赵敏", "刘芳"],
            "auto_resolve": True,
            "require_consensus": False
        }

        # 会议控制：最小间隔（秒），防止频繁开会（优化为120秒=2分钟）
        self.min_meeting_interval = 120
        self.last_meeting_time: Dict[str, datetime] = {}  # agent_name -> last_meeting_time

        # 会议类型冷却时间（优化后：检查点会议使用较短冷却）
        self.meeting_type_cooldown = {
            "checkpoint": 120,   # 检查点会议：2分钟
            "general": 180,      # 普通会议：3分钟
            "standup": 86400,    # 站会：24小时（保留）
            "review": 180,       # 评审会：3分钟
            "retrospective": 600  # 复盘会：10分钟
        }
        self.last_meeting_by_type: Dict[str, datetime] = {}  # meeting_type -> last_meeting_time

        # 会议互斥锁：防止同一Agent同时参与多场会议
        self.agent_in_meeting: Dict[str, str] = {}  # agent_name -> meeting_id

        # 持久化回调（用于保存到数据库）
        self.persistence_callback: Optional[Callable] = None

    def set_persistence_callback(self, callback: Callable):
        """设置持久化回调函数"""
        self.persistence_callback = callback

    def schedule_meeting(
        self,
        topic: str,
        participants: List[str],
        agenda: List[AgendaItem],
        delay_seconds: int = 0,
        skip_interval_check: bool = False,
        meeting_type: str = "general"
    ) -> Optional[str]:
        """安排会议（增强版：支持间隔检查、互斥锁和基于类型的冷却）"""
        # 检查会议间隔（紧急会议可跳过检查）
        if not skip_interval_check:
            now = datetime.now()

            # 检查Agent级别的间隔
            for participant in participants:
                if participant in self.last_meeting_time:
                    elapsed = (now - self.last_meeting_time[participant]).total_seconds()
                    if elapsed < self.min_meeting_interval:
                        print(f"[Meeting] {participant} 最近刚开过会，跳过本次会议")
                        return None

            # 检查会议类型的冷却时间
            if meeting_type in self.meeting_type_cooldown:
                if meeting_type in self.last_meeting_by_type:
                    elapsed = (now - self.last_meeting_by_type[meeting_type]).total_seconds()
                    cooldown = self.meeting_type_cooldown[meeting_type]
                    if elapsed < cooldown:
                        print(f"[Meeting] {meeting_type} 类型会议冷却中（剩余 {int(cooldown - elapsed)}秒），跳过本次会议")
                        return None

        # 检查Agent互斥：同一时间只能参加一场会议
        for participant in participants:
            if participant in self.agent_in_meeting:
                existing_meeting_id = self.agent_in_meeting[participant]
                print(f"[Meeting] {participant} 正在参与会议 {existing_meeting_id}，跳过新会议")
                return None

        # 根据会议类型生成带前缀的ID
        meeting_id = f"{meeting_type}_meeting_{datetime.now().timestamp()}"

        meeting = MeetingRecord(
            meeting_id=meeting_id,
            topic=topic,
            status=MeetingStatus.SCHEDULED,
            participants=participants,
            agenda=agenda,
            start_time=datetime.now(),
            end_time=None,
            decisions=[],
            conflicts=[],
            notes=[],
            action_items=[]
        )

        self.active_meetings[meeting_id] = meeting

        # 锁定参与Agent
        for participant in participants:
            self.agent_in_meeting[participant] = meeting_id

        # 记录会议类型的最后开会时间
        self.last_meeting_by_type[f"{meeting_type}_meeting"] = datetime.now()

        if delay_seconds > 0:
            asyncio.create_task(self._start_meeting_delayed(meeting_id, delay_seconds))
        else:
            asyncio.create_task(self._start_meeting(meeting_id))

        return meeting_id

    async def _start_meeting_delayed(self, meeting_id: str, delay_seconds: int):
        """延迟启动会议"""
        await asyncio.sleep(delay_seconds)
        await self._start_meeting(meeting_id)

    async def _start_meeting(self, meeting_id: str):
        """启动会议"""
        if meeting_id not in self.active_meetings:
            return

        meeting = self.active_meetings[meeting_id]
        meeting.status = MeetingStatus.IN_PROGRESS
        meeting.start_time = datetime.now()

        print(f"[Meeting] 会议 {meeting_id} 开始: {meeting.topic}")
        print(f"[Meeting] 参与者: {', '.join(meeting.participants)}")
        print(f"[Meeting] 议程: {', '.join([item.value for item in meeting.agenda])}")

    async def add_participant(self, meeting_id: str, participant_name: str):
        """添加参与者"""
        if meeting_id in self.active_meetings:
            meeting = self.active_meetings[meeting_id]
            if participant_name not in meeting.participants:
                meeting.participants.append(participant_name)
                print(f"[Meeting] {participant_name} 加入会议 {meeting_id}")

    async def add_note(self, meeting_id: str, note: str, author: str):
        """添加会议记录"""
        if meeting_id in self.active_meetings:
            meeting = self.active_meetings[meeting_id]
            meeting.notes.append(f"[{author}] {note}")
            print(f"[Meeting] 会议记录: {note} (by {author})")

    async def report_conflict(
        self,
        meeting_id: str,
        conflict_type: str,
        description: str,
        involved_agents: List[str],
        reporter: str
    ):
        """报告冲突"""
        if meeting_id not in self.active_meetings:
            return None

        meeting = self.active_meetings[meeting_id]
        conflict = {
            "type": conflict_type,
            "description": description,
            "involved_agents": involved_agents,
            "reporter": reporter,
            "timestamp": datetime.now().isoformat()
        }

        meeting.conflicts.append(conflict)
        print(f"[Meeting] 冲突报告: {conflict_type} - {description}")

        # 如果启用了自动解决，尝试解决冲突
        if self.conflict_rules["auto_resolve"]:
            resolution = await self._resolve_conflict(meeting_id, conflict)
            if resolution:
                meeting.decisions.append(resolution)
                print(f"[Meeting] 冲突已解决: {resolution['description']}")

        return conflict

    async def _resolve_conflict(
        self,
        meeting_id: str,
        conflict: Dict
    ) -> Optional[Dict]:
        """根据优先级规则解决冲突"""
        involved_agents = conflict["involved_agents"]

        # 按优先级排序
        sorted_agents = sorted(
            involved_agents,
            key=lambda x: self._get_agent_priority(x)
        )

        # 最高优先级的Agent决定解决方案
        highest_priority_agent = sorted_agents[0]

        resolution = {
            "type": "conflict_resolution",
            "description": f"由 {highest_priority_agent} 根据优先级规则解决",
            "conflict_type": conflict["type"],
            "resolved_by": highest_priority_agent,
            "timestamp": datetime.now().isoformat()
        }

        return resolution

    def _get_agent_priority(self, agent_name: str) -> int:
        """获取Agent优先级（数值越小优先级越高）"""
        try:
            return self.conflict_rules["priority_order"].index(agent_name)
        except ValueError:
            return len(self.conflict_rules["priority_order"])

    async def make_decision(
        self,
        meeting_id: str,
        decision_type: str,
        description: str,
        proposed_by: str,
        requires_consensus: bool = False
    ) -> bool:
        """做出决策"""
        if meeting_id not in self.active_meetings:
            return False

        meeting = self.active_meetings[meeting_id]

        decision = {
            "type": decision_type,
            "description": description,
            "proposed_by": proposed_by,
            "requires_consensus": requires_consensus,
            "timestamp": datetime.now().isoformat()
        }

        # 如果需要共识，这里可以实现投票机制
        if requires_consensus and self.conflict_rules["require_consensus"]:
            # TODO: 实现投票机制
            pass

        meeting.decisions.append(decision)
        print(f"[Meeting] 决策: {description} (by {proposed_by})")

        return True

    async def sync_status(
        self,
        meeting_id: str,
        agent_name: str,
        status: Dict
    ):
        """同步Agent状态（增强版：支持详细状态和洞察）"""
        if meeting_id not in self.active_meetings:
            return

        meeting = self.active_meetings[meeting_id]

        # 构建详细状态报告
        current_task = status.get('current_task', 'idle')
        progress = status.get('progress', 0)
        insights = status.get('insights', [])
        recent_tasks = status.get('recent_tasks', [])
        work_summary = status.get('work_summary', '')

        # 记录状态 - 增强版格式
        note_parts = []
        note_parts.append(f"📋 {agent_name} 状态: {current_task or '无'} (进度: {int(progress * 100)}%)")

        # 添加工作总结
        if work_summary:
            note_parts.append(work_summary)

        # 添加洞察（每个洞察单独一行）
        if insights:
            note_parts.append("💡 工作要点:")
            for insight in insights:
                note_parts.append(f"   • {insight}")

        # 添加最近完成的任务（最多显示3个）
        completed_tasks = [t for t in recent_tasks if t.get('progress', 0) >= 1.0]
        if completed_tasks:
            task_names = [t.get('task_name', t.get('task', '任务')) for t in completed_tasks[:3]]
            note_parts.append(f"✅ 最近完成: {', '.join(task_names)}")

        # 添加进行中的任务
        in_progress_tasks = [t for t in recent_tasks if 0 < t.get('progress', 0) < 1.0]
        if in_progress_tasks:
            task_info = in_progress_tasks[-1]
            task_name = task_info.get('task_name', task_info.get('task', '任务'))
            task_progress = int(task_info.get('progress', 0) * 100)
            note_parts.append(f"🔄 进行中: {task_name} ({task_progress}%)")

        # 添加完整记录
        await self.add_note(meeting_id, "\n".join(note_parts), agent_name)

        # 更新最后开会时间（Agent级别）
        self.last_meeting_time[agent_name] = datetime.now()

        # 更新会议类型的最后开会时间（从会议ID中提取类型）
        if "_" in meeting_id:
            meeting_type = meeting_id.split("_")[0] + "_meeting"
            self.last_meeting_by_type[meeting_type] = datetime.now()

    async def complete_meeting(self, meeting_id: str, summary: str, agents_dict: Dict = None):
        """完成会议（增强版：持久化到数据库并提取学习）"""
        if meeting_id not in self.active_meetings:
            return

        meeting = self.active_meetings[meeting_id]
        meeting.status = MeetingStatus.COMPLETED
        meeting.end_time = datetime.now()

        # 添加总结
        await self.add_note(meeting_id, f"会议总结: {summary}", "System")

        # 从会议中提取学习内容
        await self._extract_learnings_from_meeting(meeting, agents_dict)

        # 调用持久化回调（保存到数据库）
        if self.persistence_callback:
            try:
                await self.persistence_callback(meeting.to_dict())
                print(f"[Meeting] 会议 {meeting_id} 已持久化到数据库")
            except Exception as e:
                print(f"[Meeting] 持久化会议失败: {e}")

        # 释放Agent锁定
        for participant in meeting.participants:
            if participant in self.agent_in_meeting and self.agent_in_meeting[participant] == meeting_id:
                del self.agent_in_meeting[participant]

        # 移动到历史记录
        self.meeting_history.append(meeting)
        del self.active_meetings[meeting_id]

        print(f"[Meeting] 会议 {meeting_id} 已完成")
        print(f"[Meeting] 总结: {summary}")

    async def _extract_learnings_from_meeting(self, meeting: MeetingRecord, agents_dict: Dict = None):
        """从会议中提取学习内容"""
        if not agents_dict:
            return

        # 1. 从决策中提取成功模式
        for decision in meeting.decisions:
            if decision.get('type') == 'conflict_resolution':
                # 冲突解决是成功的学习模式
                resolved_by = decision.get('resolved_by', '')
                if resolved_by in agents_dict:
                    agent = agents_dict[resolved_by]
                    context = f"会议: {meeting.topic}, 冲突类型: {decision.get('conflict_type', '')}"
                    lesson = f"成功解决了{decision.get('conflict_type', '')}类型的冲突，解决方案: {decision.get('description', '')}"
                    await agent.learn_from_success(context=context, lesson=lesson, effectiveness=0.9)

        # 2. 从会议记录中提取最佳实践
        for note in meeting.notes:
            # 查找包含"成功"、"有效"、"好"等关键词的记录
            if any(keyword in note for keyword in ['成功', '有效', '好', '最佳', '优秀']):
                # 尝试从记录中提取参与者名称
                for participant in meeting.participants:
                    if participant in note and participant in agents_dict:
                        agent = agents_dict[participant]
                        context = f"会议: {meeting.topic}"
                        lesson = f"在会议中分享了有价值的见解: {note}"
                        await agent.learn_from_success(context=context, lesson=lesson, effectiveness=0.85)

        # 3. 从冲突中提取需要避免的错误
        for conflict in meeting.conflicts:
            involved_agents = conflict.get('involved_agents', [])
            for agent_name in involved_agents:
                if agent_name in agents_dict:
                    agent = agents_dict[agent_name]
                    context = f"会议: {meeting.topic}, 冲突类型: {conflict.get('type', '')}"
                    lesson = f"在{conflict.get('type', '')}类型的冲突中遇到了问题: {conflict.get('description', '')}"
                    await agent.learn_from_failure(context=context, lesson=lesson)

    async def cancel_meeting(self, meeting_id: str, reason: str):
        """取消会议"""
        if meeting_id not in self.active_meetings:
            return

        meeting = self.active_meetings[meeting_id]
        meeting.status = MeetingStatus.CANCELLED
        meeting.end_time = datetime.now()

        await self.add_note(meeting_id, f"会议取消: {reason}", "System")

        # 释放Agent锁定
        for participant in meeting.participants:
            if participant in self.agent_in_meeting and self.agent_in_meeting[participant] == meeting_id:
                del self.agent_in_meeting[participant]

        self.meeting_history.append(meeting)
        del self.active_meetings[meeting_id]

        print(f"[Meeting] 会议 {meeting_id} 已取消: {reason}")

    def get_meeting(self, meeting_id: str) -> Optional[MeetingRecord]:
        """获取会议信息"""
        if meeting_id in self.active_meetings:
            return self.active_meetings[meeting_id]

        for meeting in self.meeting_history:
            if meeting.meeting_id == meeting_id:
                return meeting

        return None

    def get_active_meetings(self) -> List[MeetingRecord]:
        """获取所有活动会议"""
        return list(self.active_meetings.values())

    def get_meeting_history(
        self,
        limit: int = 10,
        participant: Optional[str] = None
    ) -> List[MeetingRecord]:
        """获取会议历史"""
        history = self.meeting_history

        if participant:
            history = [
                m for m in history
                if participant in m.participants
            ]

        return history[-limit:]


# 全局会议管理器实例
meeting_manager = MeetingManager()


def get_meeting_manager() -> MeetingManager:
    """获取会议管理器实例"""
    return meeting_manager
