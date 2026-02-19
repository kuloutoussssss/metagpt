"""
Agents 模块
"""
from .base_agent import BaseAgent
from .product_manager_v2 import ProductManagerV2
from .architect_v2 import ArchitectV2
from .engineer_v2 import EngineerV2
from .project_manager_v2 import ProjectManagerV2
from .code_reviewer import CodeReviewerV2
from .conflict_detector import ConflictDetector, Conflict, ConflictType
from .conflict_resolver import ConflictResolver, Resolution, ResolutionStrategy

__all__ = [
    'BaseAgent',
    'ProductManagerV2',
    'ArchitectV2',
    'EngineerV2',
    'ProjectManagerV2',
    'CodeReviewerV2',
    'ConflictDetector',
    'Conflict',
    'ConflictType',
    'ConflictResolver',
    'Resolution',
    'ResolutionStrategy'
]
