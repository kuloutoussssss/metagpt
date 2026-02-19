"""
会议触发器
在特定条件下自动触发各类会议
"""

from typing import Dict, Callable
from datetime import datetime
import asyncio

from .automated_meeting import AutomatedMeetingManager


class MeetingTrigger:
    """会议触发器（单例模式防止重复实例化）"""

    _instance = None

    def __new__(cls, *args, **kwargs):
        _ = args  # 忽略未使用的参数
        _ = kwargs
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, meeting_manager: AutomatedMeetingManager):
        # 防止重复初始化
        if hasattr(self, '_initialized'):
            return

        self.meeting_manager = meeting_manager
        self.project_start_time = datetime.now()
        self.triggers = {
            "architecture_complete": False,
            "code_core_complete": False,
            "version_released": False,
            "iteration_complete": False
        }
        self.event_handlers = {}
        self._initialized = True

    def register_event_handler(self, event_type: str, handler: Callable):
        """注册事件处理器"""
        self.event_handlers[event_type] = handler

    async def on_architecture_complete(self, artifacts: Dict[str, str]):
        """架构设计完成时触发架构评审会"""
        print("[MeetingTrigger] 检测到架构设计完成")

        if not self.triggers["architecture_complete"]:
            meeting_id = await self.meeting_manager.trigger_review_meeting(
                review_type="architecture_review",
                artifacts=artifacts,
                trigger_reason="架构设计完成"
            )

            if meeting_id:
                # 注册会议完成后的处理
                async def on_review_complete():
                    await self.meeting_manager.complete_review(meeting_id)

                asyncio.create_task(self._wait_for_meeting_completion(meeting_id, on_review_complete))

            self.triggers["architecture_complete"] = True

            # 触发事件处理器
            if "architecture_complete" in self.event_handlers:
                await self.event_handlers["architecture_complete"](meeting_id)

    async def on_code_module_complete(self, artifacts: Dict[str, str]):
        """核心模块代码完成时触发代码评审会"""
        print("[MeetingTrigger] 检测到核心模块代码完成")

        meeting_id = await self.meeting_manager.trigger_review_meeting(
            review_type="code_review",
            artifacts=artifacts,
            trigger_reason="核心模块代码完成"
        )

        if meeting_id:
            async def on_review_complete():
                result = await self.meeting_manager.complete_review(meeting_id)

                # 如果评审未通过，创建修改任务
                if self.meeting_manager.review_results:
                    result = self.meeting_manager.review_results[-1]
                    if not result.passed and result.action_items:
                        print(f"[MeetingTrigger] 评审未通过，创建{len(result.action_items)}个修改任务")

            asyncio.create_task(self._wait_for_meeting_completion(meeting_id, on_review_complete))

            # 触发事件处理器
            if "code_complete" in self.event_handlers:
                await self.event_handlers["code_complete"](meeting_id)

    async def on_version_release(self, metrics: Dict[str, float]):
        """版本发布时触发复盘会"""
        print("[MeetingTrigger] 检测到版本发布")

        if not self.triggers["version_released"]:
            meeting_id = await self.meeting_manager.trigger_retrospective(
                trigger_reason="版本发布",
                metrics=metrics
            )

            if meeting_id:
                async def on_retrospective_complete():
                    await self.meeting_manager.complete_retrospective(meeting_id)

                asyncio.create_task(self._wait_for_meeting_completion(meeting_id, on_retrospective_complete))

            self.triggers["version_released"] = True

            # 触发事件处理器
            if "version_release" in self.event_handlers:
                await self.event_handlers["version_release"](meeting_id)

    async def on_iteration_complete(self, metrics: Dict[str, float]):
        """迭代完成时触发复盘会"""
        print("[MeetingTrigger] 检测到迭代完成")

        meeting_id = await self.meeting_manager.trigger_retrospective(
            trigger_reason="迭代完成",
            metrics=metrics
        )

        if meeting_id:
            async def on_retrospective_complete():
                await self.meeting_manager.complete_retrospective(meeting_id)

            asyncio.create_task(self._wait_for_meeting_completion(meeting_id, on_retrospective_complete))

        self.triggers["iteration_complete"] = True

        # 触发事件处理器
        if "iteration_complete" in self.event_handlers:
            await self.event_handlers["iteration_complete"](meeting_id)

    async def _wait_for_meeting_completion(self, meeting_id: str, callback: Callable):
        """等待会议完成"""
        from .meeting_manager import meeting_manager

        while True:
            meeting = meeting_manager.get_meeting(meeting_id)
            if meeting and meeting.status.value == "completed":
                await callback()
                break
            await asyncio.sleep(1)

    def start_daily_standup_scheduler(self):
        """启动每日站会调度器（已合并到检查点会议）"""
        print("[MeetingTrigger] 每日站会已合并到检查点会议")
        return
