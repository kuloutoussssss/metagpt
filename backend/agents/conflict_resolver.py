"""
冲突解决器
基于优先级和规则的冲突解决
"""
from typing import List, Dict, Optional
from enum import Enum
from dataclasses import dataclass
from .conflict_detector import Conflict, ConflictType
from logger_config import logger


class ResolutionStrategy(Enum):
    """解决策略"""
    HIGHEST_PRIORITY = "highest_priority"  # 最高优先级
    MERGE = "merge"  # 合并
    HUMAN_INTERVENTION = "human_intervention"  # 人工干预
    MAJORITY_VOTE = "majority_vote"  # 多数投票
    LATEST_DECISION = "latest_decision"  # 最新决策


@dataclass
class Resolution:
    """解决方案"""
    conflict: Conflict
    strategy: ResolutionStrategy
    resolution: Dict
    explanation: str
    resolved_by: str  # system, human, agent_name


class ConflictResolver:
    """冲突解决器"""

    def __init__(self):
        # Agent 优先级（数字越小优先级越高）
        self.agent_priorities = {
            '张明': 1,  # 产品经理
            '李华': 2,  # 架构师
            '王伟': 3,  # 工程师
            '赵敏': 4,  # 代码审查
            '刘芳': 5,  # 项目经理
        }

        # 冲突类型对应的默认策略
        self.default_strategies = {
            ConflictType.TECH_STACK: ResolutionStrategy.HIGHEST_PRIORITY,
            ConflictType.ARCHITECTURE: ResolutionStrategy.HIGHEST_PRIORITY,
            ConflictType.API_DESIGN: ResolutionStrategy.MERGE,
            ConflictType.CODE_STYLE: ResolutionStrategy.LATEST_DECISION,
            ConflictType.REQUIREMENT: ResolutionStrategy.HUMAN_INTERVENTION,
            ConflictType.DATA_STRUCTURE: ResolutionStrategy.HIGHEST_PRIORITY
        }

    def resolve_by_priority(
        self,
        conflict: Conflict,
        all_decisions: Dict[str, Dict]
    ) -> Resolution:
        """基于优先级解决冲突"""
        agent1 = conflict.agent1
        agent2 = conflict.agent2

        priority1 = self.agent_priorities.get(agent1, 99)
        priority2 = self.agent_priorities.get(agent2, 99)

        winner = agent1 if priority1 < priority2 else agent2

        resolution = Resolution(
            conflict=conflict,
            strategy=ResolutionStrategy.HIGHEST_PRIORITY,
            resolution={
                'accepted': all_decisions[winner],
                'rejected': all_decisions[agent1] if winner == agent2 else all_decisions[agent2],
                'reason': f'{winner} 优先级更高 ({min(priority1, priority2)})'
            },
            explanation=f"采用 {winner} 的决策，因为其优先级更高",
            resolved_by='system'
        )

        logger.info(f"优先级解决冲突: {winner} 胜出")
        return resolution

    def resolve_by_merge(
        self,
        conflict: Conflict,
        all_decisions: Dict[str, Dict]
    ) -> Resolution:
        """合并解决冲突"""
        agent1 = conflict.agent1
        agent2 = conflict.agent2

        if conflict.conflict_type == ConflictType.API_DESIGN:
            # 合并 API 设计
            resolution = self._merge_api_designs(conflict, all_decisions)
        elif conflict.conflict_type == ConflictType.ARCHITECTURE:
            # 合并架构设计
            resolution = self._merge_architecture(conflict, all_decisions)
        else:
            # 默认合并策略
            resolution = Resolution(
                conflict=conflict,
                strategy=ResolutionStrategy.MERGE,
                resolution={
                    'merged': True,
                    'merged_from': [agent1, agent2]
                },
                explanation=f"合并 {agent1} 和 {agent2} 的决策",
                resolved_by='system'
            )

        logger.info(f"合并解决冲突: {agent1} 和 {agent2}")
        return resolution

    def _merge_api_designs(
        self,
        conflict: Conflict,
        all_decisions: Dict[str, Dict]
    ) -> Resolution:
        """合并 API 设计"""
        merged_endpoints = []

        # 去重合并
        seen_paths = set()
        for agent in [conflict.agent1, conflict.agent2]:
            endpoints = all_decisions[agent].get('api_design', {}).get('endpoints', [])

            for endpoint in endpoints:
                path = endpoint.get('path', '')
                method = endpoint.get('method', 'GET')
                key = f"{method} {path}"

                if key not in seen_paths:
                    seen_paths.add(key)
                    merged_endpoints.append(endpoint)

        return Resolution(
            conflict=conflict,
            strategy=ResolutionStrategy.MERGE,
            resolution={
                'api_design': {
                    'endpoints': merged_endpoints,
                    'merged_from': [conflict.agent1, conflict.agent2]
                }
            },
            explanation="合并所有 API 端点，去重复",
            resolved_by='system'
        )

    def _merge_architecture(
        self,
        conflict: Conflict,
        all_decisions: Dict[str, Dict]
    ) -> Resolution:
        """合并架构设计"""
        arch1 = all_decisions[conflict.agent1].get('architecture', {})
        arch2 = all_decisions[conflict.agent2].get('architecture', {})

        # 合并组件
        components1 = arch1.get('components', [])
        components2 = arch2.get('components', [])
        merged_components = list(set(components1 + components2))

        # 合并服务
        services1 = arch1.get('services', [])
        services2 = arch2.get('services', [])
        merged_services = list(set(services1 + services2))

        return Resolution(
            conflict=conflict,
            strategy=ResolutionStrategy.MERGE,
            resolution={
                'architecture': {
                    'components': merged_components,
                    'services': merged_services,
                    'merged_from': [conflict.agent1, conflict.agent2]
                }
            },
            explanation="合并架构组件和服务",
            resolved_by='system'
        )

    def resolve_by_human_intervention(
        self,
        conflict: Conflict
    ) -> Resolution:
        """需要人工干预"""
        return Resolution(
            conflict=conflict,
            strategy=ResolutionStrategy.HUMAN_INTERVENTION,
            resolution={
                'needs_human_review': True,
                'conflict_details': conflict.details,
                'options': [
                    f"采用 {conflict.agent1} 的决策",
                    f"采用 {conflict.agent2} 的决策",
                    "自定义方案"
                ]
            },
            explanation=f"冲突 {conflict.issue} 需要人工干预",
            resolved_by='pending'
        )

    def resolve_conflict(
        self,
        conflict: Conflict,
        all_decisions: Dict[str, Dict],
        strategy: Optional[ResolutionStrategy] = None
    ) -> Resolution:
        """解决单个冲突"""
        # 如果未指定策略，使用默认策略
        if strategy is None:
            strategy = self.default_strategies.get(
                conflict.conflict_type,
                ResolutionStrategy.HIGHEST_PRIORITY
            )

        # 根据策略解决
        if strategy == ResolutionStrategy.HIGHEST_PRIORITY:
            return self.resolve_by_priority(conflict, all_decisions)
        elif strategy == ResolutionStrategy.MERGE:
            return self.resolve_by_merge(conflict, all_decisions)
        elif strategy == ResolutionStrategy.HUMAN_INTERVENTION:
            return self.resolve_by_human_intervention(conflict)
        else:
            # 默认使用优先级
            return self.resolve_by_priority(conflict, all_decisions)

    def resolve_all_conflicts(
        self,
        conflicts: List[Conflict],
        all_decisions: Dict[str, Dict],
        strategy: Optional[ResolutionStrategy] = None
    ) -> List[Resolution]:
        """解决所有冲突"""
        resolutions = []

        for conflict in conflicts:
            resolution = self.resolve_conflict(conflict, all_decisions, strategy)
            resolutions.append(resolution)

        # 应用解决方案
        self._apply_resolutions(resolutions)

        return resolutions

    def _apply_resolutions(self, resolutions: List[Resolution]):
        """应用解决方案"""
        for resolution in resolutions:
            if resolution.resolved_by != 'pending':
                logger.info(f"应用解决方案: {resolution.explanation}")
