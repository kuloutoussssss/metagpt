"""
冲突检测器
检测 Agent 之间的决策冲突
"""
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from logger_config import logger


class ConflictType(Enum):
    """冲突类型"""
    TECH_STACK = "tech_stack"  # 技术栈冲突
    ARCHITECTURE = "architecture"  # 架构设计冲突
    API_DESIGN = "api_design"  # API 设计冲突
    CODE_STYLE = "code_style"  # 代码风格冲突
    REQUIREMENT = "requirement"  # 需求理解冲突
    DATA_STRUCTURE = "data_structure"  # 数据结构冲突


@dataclass
class Conflict:
    """冲突信息"""
    conflict_type: ConflictType
    agent1: str
    agent2: str
    issue: str
    details: Dict
    severity: str  # low, medium, high, critical
    timestamp: float


class ConflictDetector:
    """冲突检测器"""

    def __init__(self):
        self.conflicts: List[Conflict] = []
        self.decision_history: Dict[str, List[Dict]] = {}

    def detect_tech_stack_conflict(
        self,
        agent1_decisions: Dict,
        agent2_decisions: Dict
    ) -> Optional[Conflict]:
        """检测技术栈冲突"""
        tech1 = agent1_decisions.get('tech_stack', [])
        tech2 = agent2_decisions.get('tech_stack', [])

        # 检测互斥技术（如 Python vs Node.js 作为后端）
        backend_lang1 = self._get_backend_language(tech1)
        backend_lang2 = self._get_backend_language(tech2)

        if backend_lang1 and backend_lang2 and backend_lang1 != backend_lang2:
            return Conflict(
                conflict_type=ConflictType.TECH_STACK,
                agent1=agent1_decisions.get('agent', 'Agent1'),
                agent2=agent2_decisions.get('agent', 'Agent2'),
                issue=f"后端语言冲突: {backend_lang1} vs {backend_lang2}",
                details={
                    'agent1_stack': tech1,
                    'agent2_stack': tech2,
                    'backend_lang1': backend_lang1,
                    'backend_lang2': backend_lang2
                },
                severity='high',
                timestamp=__import__('time').time()
            )

        return None

    def detect_architecture_conflict(
        self,
        agent1_decisions: Dict,
        agent2_decisions: Dict
    ) -> Optional[Conflict]:
        """检测架构设计冲突"""
        arch1 = agent1_decisions.get('architecture', {})
        arch2 = agent2_decisions.get('architecture', {})

        # 检测架构模式冲突（如 monolith vs microservices）
        pattern1 = arch1.get('pattern')
        pattern2 = arch2.get('pattern')

        if pattern1 and pattern2 and pattern1 != pattern2:
            return Conflict(
                conflict_type=ConflictType.ARCHITECTURE,
                agent1=agent1_decisions.get('agent', 'Agent1'),
                agent2=agent2_decisions.get('agent', 'Agent2'),
                issue=f"架构模式冲突: {pattern1} vs {pattern2}",
                details={
                    'pattern1': pattern1,
                    'pattern2': pattern2,
                    'arch1': arch1,
                    'arch2': arch2
                },
                severity='high',
                timestamp=__import__('time').time()
            )

        return None

    def detect_api_design_conflict(
        self,
        api_designs: List[Dict]
    ) -> Optional[Conflict]:
        """检测 API 设计冲突"""
        # 收集所有 API 端点
        endpoints: Dict[str, List[Dict]] = {}

        for design in api_designs:
            agent = design.get('agent', 'Unknown')
            agent_endpoints = design.get('endpoints', [])

            for endpoint in agent_endpoints:
                key = f"{endpoint.get('method', 'GET')} {endpoint.get('path', '/')}"
                if key not in endpoints:
                    endpoints[key] = []

                endpoints[key].append({
                    'agent': agent,
                    'endpoint': endpoint
                })

        # 检测重复的端点定义
        for key, defs in endpoints.items():
            if len(defs) > 1:
                # 检查响应是否一致
                responses = [d['endpoint'].get('response') for d in defs]

                if not all(r == responses[0] for r in responses):
                    agents = ', '.join([d['agent'] for d in defs])
                    return Conflict(
                        conflict_type=ConflictType.API_DESIGN,
                        agent1=defs[0]['agent'],
                        agent2=defs[1]['agent'],
                        issue=f"API 端点冲突: {key}",
                        details={
                            'endpoint': key,
                            'conflicting_definitions': defs,
                            'responses': responses
                        },
                        severity='medium',
                        timestamp=__import__('time').time()
                    )

        return None

    def detect_code_style_conflict(
        self,
        code1: Dict,
        code2: Dict
    ) -> Optional[Conflict]:
        """检测代码风格冲突"""
        style1 = code1.get('style', {})
        style2 = code2.get('style', {})

        # 检测命名规范冲突
        naming1 = style1.get('naming', 'camelCase')
        naming2 = style2.get('naming', 'camelCase')

        if naming1 != naming2:
            return Conflict(
                conflict_type=ConflictType.CODE_STYLE,
                agent1=code1.get('agent', 'Agent1'),
                agent2=code2.get('agent', 'Agent2'),
                issue=f"命名规范冲突: {naming1} vs {naming2}",
                details={
                    'naming1': naming1,
                    'naming2': naming2,
                    'style1': style1,
                    'style2': style2
                },
                severity='low',
                timestamp=__import__('time').time()
            )

        return None

    def record_decision(self, agent: str, decision: Dict):
        """记录决策"""
        if agent not in self.decision_history:
            self.decision_history[agent] = []

        self.decision_history[agent].append({
            'decision': decision,
            'timestamp': __import__('time').time()
        })

        logger.debug(f"记录决策 - Agent: {agent}, 决策: {decision}")

    def detect_all_conflicts(self, all_decisions: Dict[str, Dict]) -> List[Conflict]:
        """检测所有冲突"""
        conflicts = []
        agents = list(all_decisions.keys())

        # 两两比较
        for i in range(len(agents)):
            for j in range(i + 1, len(agents)):
                agent1 = agents[i]
                agent2 = agents[j]

                decision1 = all_decisions[agent1]
                decision2 = all_decisions[agent2]

                # 检测各种类型的冲突
                conflict = self.detect_tech_stack_conflict(decision1, decision2)
                if conflict:
                    conflicts.append(conflict)

                conflict = self.detect_architecture_conflict(decision1, decision2)
                if conflict:
                    conflicts.append(conflict)

                conflict = self.detect_code_style_conflict(decision1, decision2)
                if conflict:
                    conflicts.append(conflict)

        # 检测 API 设计冲突
        api_designs = []
        for agent, decision in all_decisions.items():
            if 'api_design' in decision:
                api_designs.append({
                    'agent': agent,
                    'endpoints': decision['api_design'].get('endpoints', [])
                })

        api_conflict = self.detect_api_design_conflict(api_designs)
        if api_conflict:
            conflicts.append(api_conflict)

        self.conflicts = conflicts

        if conflicts:
            logger.warning(f"检测到 {len(conflicts)} 个冲突")
            for conflict in conflicts:
                logger.warning(f"  - {conflict.issue}")

        return conflicts

    def get_conflicts_by_severity(self, severity: str) -> List[Conflict]:
        """按严重程度获取冲突"""
        return [c for c in self.conflicts if c.severity == severity]

    def clear_conflicts(self):
        """清除所有冲突"""
        self.conflicts = []
        logger.info("冲突列表已清除")

    def _get_backend_language(self, tech_stack: List[str]) -> Optional[str]:
        """从技术栈中提取后端语言"""
        backend_languages = {
            'Python': 'Python',
            'Node.js': 'Node.js',
            'Java': 'Java',
            'Go': 'Go',
            'Ruby': 'Ruby',
            'C#': 'C#',
            'PHP': 'PHP'
        }

        for tech in tech_stack:
            if tech in backend_languages:
                return backend_languages[tech]

        return None
