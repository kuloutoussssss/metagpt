"""
冲突管理 API 路由
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict
from agents import (
    ConflictDetector,
    ConflictResolver,
    Conflict,
    ConflictType,
    Resolution,
    ResolutionStrategy
)
from database.database import db
from auth import require_auth

router = APIRouter(tags=["冲突管理"])


# ========== 请求模型 ==========

class AgentDecision(BaseModel):
    """Agent 决策"""
    agent: str
    tech_stack: List[str] = []
    architecture: Dict = {}
    api_design: Dict = {}
    style: Dict = {}


class ConflictRequest(BaseModel):
    """冲突检测请求"""
    decisions: Dict[str, AgentDecision]


class ResolveRequest(BaseModel):
    """冲突解决请求"""
    strategy: Optional[ResolutionStrategy] = None
    custom_resolution: Optional[Dict] = None


# ========== API 端点 ==========

@router.post("/detect", dependencies=[Depends(require_auth)])
async def detect_conflicts(request: ConflictRequest):
    """
    检测冲突

    检测多个 Agent 决策之间的冲突
    """
    try:
        # 转换为字典格式
        decisions = {}
        for agent_name, decision in request.decisions.items():
            decisions[agent_name] = decision.dict()

        # 创建冲突检测器
        detector = ConflictDetector()

        # 检测所有冲突
        conflicts = detector.detect_all_conflicts(decisions)

        return {
            "success": True,
            "conflicts": [
                {
                    "type": c.conflict_type.value,
                    "agent1": c.agent1,
                    "agent2": c.agent2,
                    "issue": c.issue,
                    "details": c.details,
                    "severity": c.severity,
                    "timestamp": c.timestamp
                }
                for c in conflicts
            ],
            "count": len(conflicts)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/resolve", dependencies=[Depends(require_auth)])
async def resolve_conflicts(
    request: ConflictRequest,
    resolve_request: ResolveRequest
):
    """
    解决冲突

    根据指定策略解决检测到的冲突
    """
    try:
        # 转换为字典格式
        decisions = {}
        for agent_name, decision in request.decisions.items():
            decisions[agent_name] = decision.dict()

        # 创建检测器和解决器
        detector = ConflictDetector()
        resolver = ConflictResolver()

        # 检测冲突
        conflicts = detector.detect_all_conflicts(decisions)

        if not conflicts:
            return {
                "success": True,
                "message": "没有检测到冲突",
                "resolutions": []
            }

        # 解决冲突
        strategy = resolve_request.strategy
        resolutions = resolver.resolve_all_conflicts(conflicts, decisions, strategy)

        # 处理自定义解决方案
        if resolve_request.custom_resolution:
            # 应用自定义解决方案
            pass

        return {
            "success": True,
            "resolutions": [
                {
                    "conflict_type": r.conflict.conflict_type.value,
                    "strategy": r.strategy.value,
                    "resolution": r.resolution,
                    "explanation": r.explanation,
                    "resolved_by": r.resolved_by
                }
                for r in resolutions
            ],
            "total_resolved": len(resolutions)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/strategies", dependencies=[Depends(require_auth)])
async def get_resolution_strategies():
    """
    获取可用的解决策略

    返回所有可用的冲突解决策略及其说明
    """
    strategies = {
        "highest_priority": {
            "name": "最高优先级",
            "description": "使用优先级最高的 Agent 的决策",
            "agent_priorities": {
                "张明": 1,  # 产品经理
                "李华": 2,  # 架构师
                "王伟": 3,  # 工程师
                "赵敏": 4,  # 代码审查
                "刘芳": 5   # 项目经理
            }
        },
        "merge": {
            "name": "合并",
            "description": "合并所有 Agent 的决策，去重复",
            "example": "API 设计合并时，合并所有端点"
        },
        "human_intervention": {
            "name": "人工干预",
            "description": "需要用户手动选择解决方案",
            "example": "需求理解冲突时，需要用户确认"
        },
        "majority_vote": {
            "name": "多数投票",
            "description": "使用大多数 Agent 同意的方案",
            "example": "3 个 Agent 同意方案 A，2 个同意方案 B，则采用 A"
        },
        "latest_decision": {
            "name": "最新决策",
            "description": "使用最新提交的决策",
            "example": "代码风格冲突时，使用最新提交的风格"
        }
    }

    return strategies


@router.get("/types", dependencies=[Depends(require_auth)])
async def get_conflict_types():
    """
    获取冲突类型

    返回所有可检测的冲突类型
    """
    return {
        "conflict_types": [
            {
                "type": "tech_stack",
                "name": "技术栈冲突",
                "description": "Agent 选择了互斥的技术栈",
                "example": "一个 Agent 选择 Python，另一个选择 Node.js 作为后端"
            },
            {
                "type": "architecture",
                "name": "架构设计冲突",
                "description": "Agent 选择了不同的架构模式",
                "example": "一个 Agent 选择单体架构，另一个选择微服务架构"
            },
            {
                "type": "api_design",
                "name": "API 设计冲突",
                "description": "多个 Agent 定义了相同但不同的 API 端点",
                "example": "两个 Agent 定义了相同的路由但返回不同的响应"
            },
            {
                "type": "code_style",
                "name": "代码风格冲突",
                "description": "Agent 使用了不同的代码风格",
                "example": "一个使用 camelCase，另一个使用 snake_case"
            },
            {
                "type": "requirement",
                "name": "需求理解冲突",
                "description": "Agent 对需求的理解不一致",
                "example": "一个 Agent 理解为 A 功能，另一个理解为 B 功能"
            },
            {
                "type": "data_structure",
                "name": "数据结构冲突",
                "description": "Agent 设计了冲突的数据结构",
                "example": "对同一个实体使用了不同的字段定义"
            }
        ]
    }


@router.post("/simulated", dependencies=[Depends(require_auth)])
async def simulated_conflict_resolution(
    project_id: str,
    strategy: ResolutionStrategy = ResolutionStrategy.HIGHEST_PRIORITY
):
    """
    模拟冲突解决

    基于项目的当前状态模拟冲突检测和解决
    """
    try:
        # 获取项目的所有 Agent 决策
        # 这里需要从数据库或内存中获取实际的决策
        # 暂时返回模拟数据

        return {
            "success": True,
            "message": "冲突检测和解决完成",
            "project_id": project_id,
            "strategy_used": strategy.value,
            "simulated": True
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
