"""
自动化会议管理模块
实现三种自动化会议：每日站会、评审会、复盘会
"""

from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import asyncio

from .meeting_manager import meeting_manager, AgendaItem


class MeetingType(Enum):
    """会议类型"""
    DAILY_STANDUP = "daily_standup"  # 每日站会
    REVIEW = "review"  # 评审会
    RETROSPECTIVE = "retrospective"  # 复盘会


@dataclass
class StandupStatus:
    """站会状态报告"""
    agent_name: str
    yesterday_completed: List[str]
    today_plan: List[str]
    blockers: List[str]
    progress: float = 0.0
    current_task: str = ""

    def to_dict(self) -> Dict:
        return {
            "agent_name": self.agent_name,
            "yesterday_completed": self.yesterday_completed,
            "today_plan": self.today_plan,
            "blockers": self.blockers,
            "progress": self.progress,
            "current_task": self.current_task
        }


@dataclass
class ReviewResult:
    """评审结果"""
    review_id: str
    review_type: str  # "design", "code", "architecture"
    passed: bool
    issues: List[str]
    suggestions: List[str]
    action_items: List[Dict]
    reviewed_by: List[str]
    review_time: datetime

    def to_dict(self) -> Dict:
        return {
            "review_id": self.review_id,
            "review_type": self.review_type,
            "passed": self.passed,
            "issues": self.issues,
            "suggestions": self.suggestions,
            "action_items": self.action_items,
            "reviewed_by": self.reviewed_by,
            "review_time": self.review_time.isoformat()
        }


@dataclass
class RetrospectiveReport:
    """复盘报告"""
    retrospective_id: str
    project_id: str
    duration: str
    metrics: Dict[str, float]
    bottlenecks: List[str]
    patterns: List[str]
    optimization_suggestions: List[str]
    report_time: datetime

    def to_dict(self) -> Dict:
        return {
            "retrospective_id": self.retrospective_id,
            "project_id": self.project_id,
            "duration": self.duration,
            "metrics": self.metrics,
            "bottlenecks": self.bottlenecks,
            "patterns": self.patterns,
            "optimization_suggestions": self.optimization_suggestions,
            "report_time": self.report_time.isoformat()
        }


class AutomatedMeetingManager:
    """自动化会议管理器"""

    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        _ = args  # 忽略未使用的参数
        _ = kwargs
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, agents_dict: Dict = None, project_id: str = None):
        # 防止重复初始化
        if AutomatedMeetingManager._initialized:
            return

        self.agents_dict = agents_dict or {}
        self.project_id = project_id or ""
        self.standup_reports: Dict[str, StandupStatus] = {}
        self.review_results: List[ReviewResult] = []
        self.retrospective_reports: List[RetrospectiveReport] = []

        # 每日站会配置
        self.standup_time = "09:00"  # 每日站会时间
        self.last_standup_date: Optional[datetime] = None
        self._standup_scheduler_running = False  # 防止重复启动调度器

        # 评审规则
        self.review_rules = {
            "design_review": {
                "required_sections": ["需求分析", "架构设计", "接口定义"],
                "checkers": ["李华", "张明"],
                "auto_approve": False
            },
            "code_review": {
                "required_checks": ["代码规范", "安全性", "性能"],
                "checkers": ["赵敏"],
                "auto_approve": False
            },
            "architecture_review": {
                "required_sections": ["技术选型", "架构设计", "扩展性"],
                "checkers": ["李华"],
                "auto_approve": False
            }
        }

        # 复盘触发条件
        self.retrospective_triggers = {
            "version_release": False,
            "iteration_complete": False,
            "critical_bug_fixed": False
        }

        # 持久化回调
        self.persistence_callback = None

        AutomatedMeetingManager._initialized = True

    def set_persistence_callback(self, callback):
        """设置持久化回调"""
        self.persistence_callback = callback

    def update_agents(self, agents_dict: Dict, project_id: str):
        """更新Agent信息（用于单例模式）"""
        self.agents_dict = agents_dict
        self.project_id = project_id

    async def schedule_daily_standup(self, delay_hours: int = 0):
        """安排每日站会（防重复调度）"""
        if self._standup_scheduler_running:
            print("[AutomatedMeeting] 站会调度器已在运行，跳过重复启动")
            return

        self._standup_scheduler_running = True

        if delay_hours > 0:
            await asyncio.sleep(delay_hours * 3600)

        # 检查是否已执行过今日站会
        today = datetime.now().date()
        if self.last_standup_date == today:
            print("[AutomatedMeeting] 今日站会已完成，跳过")
            self._standup_scheduler_running = False
            return

        # 安排站会（使用 standup 类型前缀）
        participants = list(self.agents_dict.keys())
        meeting_id = meeting_manager.schedule_meeting(
            topic=f"每日站会 - {datetime.now().strftime('%Y-%m-%d')}",
            participants=participants,
            agenda=[AgendaItem.STATUS_SYNC],
            skip_interval_check=True,
            meeting_type="standup"
        )

        if meeting_id:
            print(f"[AutomatedMeeting] 已安排每日站会: {meeting_id}")

            # 24小时后再次安排
            asyncio.create_task(self.schedule_daily_standup(24))
        else:
            # 如果会议未能安排（例如Agent被锁定），稍后重试
            await asyncio.sleep(60)
            self._standup_scheduler_running = False
            asyncio.create_task(self.schedule_daily_standup())

    async def collect_standup_status(self, agent_name: str) -> StandupStatus:
        """收集Agent站会状态"""
        agent = self.agents_dict.get(agent_name)
        if not agent:
            return None

        # 获取Agent状态
        status = {
            "agent_name": agent_name,
            "yesterday_completed": [],
            "today_plan": [],
            "blockers": [],
            "progress": 0.0,
            "current_task": ""
        }

        # 尝试调用Agent的get_status方法
        if hasattr(agent, 'get_status'):
            agent_status = await agent.get_status()
            status.update(agent_status)

        standup_status = StandupStatus(**status)
        self.standup_reports[agent_name] = standup_status

        return standup_status

    async def generate_standup_briefing(self, meeting_id: str) -> str:
        """生成站会简报"""
        _ = meeting_id  # 忽略未使用的参数
        # 收集所有Agent状态
        for agent_name in self.agents_dict.keys():
            await self.collect_standup_status(agent_name)

        # 生成简报
        briefing_lines = [
            f"📊 每日站会简报 - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            ""
        ]

        # 各Agent状态
        for agent_name, status in self.standup_reports.items():
            briefing_lines.append(f"## {agent_name}")
            briefing_lines.append(f"**当前进度**: {int(status.progress * 100)}%")
            briefing_lines.append(f"**当前任务**: {status.current_task or '无'}")

            if status.yesterday_completed:
                briefing_lines.append(f"✅ 昨日完成: {', '.join(status.yesterday_completed)}")

            if status.today_plan:
                briefing_lines.append(f"📋 今日计划: {', '.join(status.today_plan)}")

            if status.blockers:
                briefing_lines.append(f"⚠️ 阻塞问题: {', '.join(status.blockers)}")

            briefing_lines.append("")

        # 汇总阻塞问题
        all_blockers = []
        for status in self.standup_reports.values():
            all_blockers.extend(status.blockers)

        if all_blockers:
            briefing_lines.append("## 🚨 需要关注的阻塞问题")
            for blocker in set(all_blockers):
                briefing_lines.append(f"- {blocker}")
            briefing_lines.append("")

        briefing = "\n".join(briefing_lines)
        return briefing

    async def create_blocker_tasks(self, blockers: List[str]) -> List[Dict]:
        """将阻塞问题创建为任务"""
        tasks = []

        for blocker in blockers:
            task = {
                "task_id": f"blocker_{datetime.now().timestamp()}",
                "title": f"解决阻塞: {blocker}",
                "description": blocker,
                "priority": "high",
                "status": "pending",
                "created_at": datetime.now().isoformat(),
                "assigned_to": "待分配"
            }
            tasks.append(task)
            print(f"[AutomatedMeeting] 创建阻塞任务: {blocker}")

        return tasks

    async def trigger_review_meeting(
        self,
        review_type: str,
        artifacts: Dict[str, str],
        trigger_reason: str
    ) -> Optional[str]:
        """触发评审会议（使用 review 类型前缀）"""
        if review_type not in self.review_rules:
            print(f"[AutomatedMeeting] 未知的评审类型: {review_type}")
            return None

        # 获取评审规则
        rule = self.review_rules[review_type]
        participants = rule["checkers"]
        required_sections = rule.get("required_sections", [])

        # 安排评审会议（使用 review 类型前缀）
        meeting_id = meeting_manager.schedule_meeting(
            topic=f"{review_type.replace('_', ' ').title()} - {trigger_reason}",
            participants=participants,
            agenda=[AgendaItem.DECISION_MAKING],
            skip_interval_check=True,
            meeting_type="review"
        )

        if meeting_id:
            print(f"[AutomatedMeeting] 已触发评审会议: {meeting_id}")

            # 执行评审
            _ = await self.perform_review(
                meeting_id=meeting_id,
                review_type=review_type,
                artifacts=artifacts,
                required_sections=required_sections,
                participants=participants
            )

            return meeting_id

        return None

    async def perform_review(
        self,
        meeting_id: str,
        review_type: str,
        artifacts: Dict[str, str],
        required_sections: List[str],
        participants: List[str]
    ) -> ReviewResult:
        """执行评审"""
        issues = []
        suggestions = []
        action_items = []

        # 检查必需章节
        for section in required_sections:
            found = False
            for artifact_name, content in artifacts.items():
                if section.lower() in artifact_name.lower() or section in content:
                    found = True
                    break

            if not found:
                issues.append(f"缺少必需章节: {section}")

        # 检查内容一致性（简化版，实际应使用LLM）
        if len(artifacts) > 1:
            # 检查文档间的引用一致性
            artifact_names = list(artifacts.keys())
            if len(artifact_names) < 2:
                issues.append("文档不完整，缺少关联文档")

        # 判断是否通过
        passed = len(issues) == 0

        # 如果有问题，创建行动项
        if not passed:
            for issue in issues:
                action_items.append({
                    "action_id": f"action_{datetime.now().timestamp()}",
                    "description": f"修复问题: {issue}",
                    "priority": "high",
                    "status": "pending",
                    "assigned_to": participants[0] if participants else "待分配"
                })

        # 生成评审结果
        result = ReviewResult(
            review_id=f"review_{datetime.now().timestamp()}",
            review_type=review_type,
            passed=passed,
            issues=issues,
            suggestions=suggestions,
            action_items=action_items,
            reviewed_by=participants,
            review_time=datetime.now()
        )

        self.review_results.append(result)

        # 记录到会议
        await meeting_manager.make_decision(
            meeting_id=meeting_id,
            decision_type="review_result",
            description=f"评审{'通过' if passed else '未通过'}: {len(issues)}个问题",
            proposed_by="System"
        )

        return result

    async def trigger_retrospective(
        self,
        trigger_reason: str,
        metrics: Dict[str, float]
    ) -> Optional[str]:
        """触发复盘会议（使用 retrospective 类型前缀）"""
        # 安排复盘会议
        participants = ["刘芳"]  # 项目经理主导复盘
        meeting_id = meeting_manager.schedule_meeting(
            topic=f"项目复盘 - {trigger_reason}",
            participants=participants,
            agenda=[AgendaItem.EXPERIENCE_SHARING],
            skip_interval_check=True,
            meeting_type="retrospective"
        )

        if meeting_id:
            print(f"[AutomatedMeeting] 已触发复盘会议: {meeting_id}")

            # 生成复盘报告
            _ = await self.generate_retrospective_report(
                meeting_id=meeting_id,
                trigger_reason=trigger_reason,
                metrics=metrics
            )

            return meeting_id

        return None

    async def generate_retrospective_report(
        self,
        meeting_id: str,
        trigger_reason: str,
        metrics: Dict[str, float]
    ) -> RetrospectiveReport:
        """生成复盘报告"""
        bottlenecks = []
        patterns = []
        optimization_suggestions = []

        # 分析瓶颈
        avg_task_duration = metrics.get("avg_task_duration", 0)
        if avg_task_duration > 3600:  # 超过1小时
            bottlenecks.append(f"任务平均耗时较长: {avg_task_duration/60:.1f}分钟")

        bug_count = metrics.get("bug_count", 0)
        if bug_count > 5:
            bottlenecks.append(f"Bug数量较多: {bug_count}个")

        build_success_rate = metrics.get("build_success_rate", 100)
        if build_success_rate < 90:
            bottlenecks.append(f"构建成功率偏低: {build_success_rate}%")

        # 分析模式
        if metrics.get("rework_rate", 0) > 0.3:
            patterns.append("返工率较高，可能存在需求理解偏差")

        if metrics.get("async_delay", 0) > 300:
            patterns.append("Agent间协作延迟较长")

        # 生成优化建议
        if "需求理解偏差" in patterns:
            optimization_suggestions.append("增加评审会议频率，加强需求对齐")

        if "Agent间协作延迟" in patterns:
            optimization_suggestions.append("优化Agent间通信机制，减少等待时间")

        if metrics.get("bug_count", 0) > 5:
            optimization_suggestions.append("加强代码审查流程")

        # 生成报告
        report = RetrospectiveReport(
            retrospective_id=f"retro_{datetime.now().timestamp()}",
            project_id=self.project_id,
            duration=trigger_reason,
            metrics=metrics,
            bottlenecks=bottlenecks,
            patterns=patterns,
            optimization_suggestions=optimization_suggestions,
            report_time=datetime.now()
        )

        self.retrospective_reports.append(report)

        # 记录到会议
        await meeting_manager.add_note(
            meeting_id=meeting_id,
            note=f"复盘报告已生成，发现{len(bottlenecks)}个瓶颈，{len(optimization_suggestions)}条优化建议",
            author="System"
        )

        return report

    async def complete_standup(self, meeting_id: str):
        """完成站会"""
        # 生成简报
        briefing = await self.generate_standup_briefing(meeting_id)

        # 收集所有阻塞问题
        all_blockers = []
        for status in self.standup_reports.values():
            all_blockers.extend(status.blockers)

        # 创建阻塞任务
        if all_blockers:
            blocker_tasks = await self.create_blocker_tasks(all_blockers)
            briefing += f"\n\n## 📝 已创建 {len(blocker_tasks)} 个阻塞任务"
        else:
            blocker_tasks = []

        # 完成会议
        await meeting_manager.complete_meeting(
            meeting_id=meeting_id,
            summary=briefing,
            agents_dict=self.agents_dict
        )

        # 更新最后站会日期
        self.last_standup_date = datetime.now().date()

        # 持久化
        if self.persistence_callback:
            await self.persistence_callback({
                "meeting_type": "standup",
                "meeting_id": meeting_id,
                "briefing": briefing,
                "blocker_tasks": blocker_tasks
            })

    async def complete_review(self, meeting_id: str):
        """完成评审会议"""
        if self.review_results:
            result = self.review_results[-1]

            summary = f"评审{'通过' if result.passed else '未通过'}\n"
            if result.issues:
                summary += f"\n问题: {len(result.issues)}个\n"
                for issue in result.issues:
                    summary += f"- {issue}\n"

            if result.action_items:
                summary += f"\n行动项: {len(result.action_items)}个\n"

            await meeting_manager.complete_meeting(
                meeting_id=meeting_id,
                summary=summary,
                agents_dict=self.agents_dict
            )

            # 持久化
            if self.persistence_callback:
                await self.persistence_callback({
                    "meeting_type": "review",
                    "meeting_id": meeting_id,
                    "review_result": result.to_dict()
                })

    async def complete_retrospective(self, meeting_id: str):
        """完成复盘会议"""
        if self.retrospective_reports:
            report = self.retrospective_reports[-1]

            summary = f"复盘报告\n"
            summary += f"\n瓶颈: {len(report.bottlenecks)}个\n"
            for bottleneck in report.bottlenecks:
                summary += f"- {bottleneck}\n"

            summary += f"\n优化建议: {len(report.optimization_suggestions)}条\n"
            for suggestion in report.optimization_suggestions:
                summary += f"- {suggestion}\n"

            await meeting_manager.complete_meeting(
                meeting_id=meeting_id,
                summary=summary,
                agents_dict=self.agents_dict
            )

            # 持久化
            if self.persistence_callback:
                await self.persistence_callback({
                    "meeting_type": "retrospective",
                    "meeting_id": meeting_id,
                    "report": report.to_dict()
                })
