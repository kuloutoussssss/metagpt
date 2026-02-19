"""
API 文档增强路由
提供 API 使用示例、测试接口等功能
"""

import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
import json
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/docs", tags=["api-docs"])


# ========== API 示例 ==========

API_EXAMPLES = {
    "create_project": {
        "description": "创建新项目",
        "method": "POST",
        "endpoint": "/api/projects",
        "request_body": {
            "requirement": "创建一个简单的待办事项管理应用",
            "tech_stack": "python",
            "project_type": "Web应用"
        },
        "response": {
            "status": "success",
            "project_id": "proj_20240101120000",
            "message": "项目创建成功"
        }
    },
    "list_projects": {
        "description": "列出所有项目",
        "method": "GET",
        "endpoint": "/api/projects",
        "parameters": {
            "page": 1,
            "page_size": 20,
            "status": "all"
        },
        "response": {
            "status": "success",
            "projects": [],
            "total": 0,
            "page": 1,
            "page_size": 20
        }
    },
    "get_project": {
        "description": "获取项目详情",
        "method": "GET",
        "endpoint": "/api/projects/{project_id}",
        "parameters": {
            "project_id": "proj_20240101120000"
        },
        "response": {
            "status": "success",
            "project": {}
        }
    },
    "retry_project": {
        "description": "重试项目",
        "method": "POST",
        "endpoint": "/api/projects/{project_id}/retry",
        "parameters": {
            "project_id": "proj_20240101120000"
        },
        "request_body": {
            "new_requirement": "增加用户认证功能"
        },
        "response": {
            "status": "success",
            "message": "项目重试成功"
        }
    },
    "add_requirement": {
        "description": "添加项目需求",
        "method": "POST",
        "endpoint": "/api/projects/{project_id}/requirements",
        "parameters": {
            "project_id": "proj_20240101120000"
        },
        "request_body": {
            "description": "支持用户注册和登录",
            "priority": "high"
        },
        "response": {
            "status": "success",
            "requirement": {}
        }
    },
}


@router.get("/examples")
async def get_api_examples():
    """
    获取所有 API 使用示例

    Returns:
        API 示例列表
    """
    return {
        "status": "success",
        "examples": API_EXAMPLES
    }


@router.get("/examples/{example_name}")
async def get_api_example(example_name: str):
    """
    获取指定 API 的使用示例

    Args:
        example_name: 示例名称

    Returns:
        API 示例
    """
    if example_name not in API_EXAMPLES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"未找到示例: {example_name}"
        )

    return {
        "status": "success",
        "example": API_EXAMPLES[example_name]
    }


# ========== API 测试 ==========

@router.post("/test")
async def test_api_endpoint(request: dict):
    """
    测试 API 端点

    Args:
        request: {
            "method": str,
            "endpoint": str,
            "headers": dict (可选）,
            "body": any (可选）
        }

    Returns:
        API 响应
    """
    method = request.get("method", "GET").upper()
    endpoint = request.get("endpoint", "")
    headers = request.get("headers", {})
    body = request.get("body")

    if not endpoint:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="端点不能为空"
        )

    try:
        # 这里简化处理，实际应该调用对应的 FastAPI 路由
        # 返回模拟响应
        return {
            "status": "success",
            "message": "API 测试功能需要集成到 FastAPI 测试客户端",
            "method": method,
            "endpoint": endpoint,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"[API文档] 测试端点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"测试失败: {str(e)}"
        )


# ========== API 文档 ==========

@router.get("/endpoints")
async def list_all_endpoints():
    """
    列出所有 API 端点

    Returns:
        端点列表
    """
    endpoints = {
        "项目管理": [
            {
                "method": "POST",
                "path": "/api/projects",
                "description": "创建新项目",
                "auth": True
            },
            {
                "method": "GET",
                "path": "/api/projects",
                "description": "列出所有项目",
                "auth": True
            },
            {
                "method": "GET",
                "path": "/api/projects/{project_id}",
                "description": "获取项目详情",
                "auth": True
            },
            {
                "method": "DELETE",
                "path": "/api/projects/{project_id}",
                "description": "删除项目",
                "auth": True
            },
            {
                "method": "POST",
                "path": "/api/projects/{project_id}/retry",
                "description": "重试项目",
                "auth": True
            },
            {
                "method": "POST",
                "path": "/api/projects/{project_id}/requirements",
                "description": "添加项目需求",
                "auth": True
            },
        ],
        "用户认证": [
            {
                "method": "POST",
                "path": "/api/auth/register",
                "description": "用户注册",
                "auth": False
            },
            {
                "method": "POST",
                "path": "/api/auth/login",
                "description": "用户登录",
                "auth": False
            },
            {
                "method": "POST",
                "path": "/api/auth/refresh",
                "description": "刷新Token",
                "auth": True
            },
        ],
        "模板管理": [
            {
                "method": "GET",
                "path": "/api/templates",
                "description": "列出所有模板",
                "auth": True
            },
            {
                "method": "GET",
                "path": "/api/templates/{template_id}",
                "description": "获取模板详情",
                "auth": True
            },
        ],
        "配置管理": [
            {
                "method": "GET",
                "path": "/api/config",
                "description": "获取配置",
                "auth": True
            },
            {
                "method": "POST",
                "path": "/api/config",
                "description": "更新配置",
                "auth": True,
                "admin_only": True
            },
        ],
        "健康检查": [
            {
                "method": "GET",
                "path": "/api/health",
                "description": "健康检查",
                "auth": False
            },
            {
                "method": "GET",
                "path": "/api/health/ready",
                "description": "就绪检查",
                "auth": False
            },
        ],
        "WebSocket": [
            {
                "method": "WS",
                "path": "/ws/{project_id}",
                "description": "项目实时更新",
                "auth": True
            },
        ]
    }

    return {
        "status": "success",
        "endpoints": endpoints,
        "total": sum(len(v) for v in endpoints.values())
    }


@router.get("/changelog")
async def get_api_changelog():
    """
    获取 API 变更日志

    Returns:
        变更日志
    """
    changelog = [
        {
            "version": "1.2.0",
            "date": "2024-01-15",
            "changes": [
                "新增项目重试功能",
                "增强错误处理和日志记录",
                "优化数据库查询性能",
                "添加 WebSocket 心跳机制"
            ]
        },
        {
            "version": "1.1.0",
            "date": "2024-01-01",
            "changes": [
                "新增用户认证系统",
                "添加项目需求管理",
                "支持多 Agent 协作",
                "实现会议和冲突解决机制"
            ]
        },
        {
            "version": "1.0.0",
            "date": "2023-12-01",
            "changes": [
                "初始版本发布",
                "支持基础项目管理功能",
                "实现产品经理和架构师 Agent"
            ]
        }
    ]

    return {
        "status": "success",
        "changelog": changelog
    }


# ========== API 使用统计 ==========

@router.get("/usage")
async def get_api_usage_stats():
    """
    获取 API 使用统计

    Returns:
        使用统计
    """
    # 简化处理，实际应该从数据库或日志中统计
    stats = {
        "total_requests": 0,
        "requests_by_endpoint": {},
        "requests_by_method": {},
        "errors": 0,
        "avg_response_time": 0.0,
        "date_range": {
            "start": datetime.now().replace(hour=0, minute=0, second=0).isoformat(),
            "end": datetime.now().isoformat()
        }
    }

    return {
        "status": "success",
        "stats": stats
    }


# ========== 常见问题 ==========

@router.get("/faq")
async def get_api_faq():
    """
    获取 API 常见问题

    Returns:
        常见问题列表
    """
    faq = [
        {
            "question": "如何获取访问 Token？",
            "answer": "调用 /api/auth/login 接口，使用用户名和密码登录，成功后返回 access_token。",
            "category": "认证"
        },
        {
            "question": "Token 有效期是多久？",
            "answer": "access_token 有效期为 30 分钟，refresh_token 有效期为 7 天。过期后需要重新登录。",
            "category": "认证"
        },
        {
            "question": "如何创建一个新项目？",
            "answer": "调用 POST /api/projects 接口，传入需求描述和技术栈。系统会自动创建项目并启动 Agent 协作。",
            "category": "项目管理"
        },
        {
            "question": "项目执行失败如何重试？",
            "answer": "调用 POST /api/projects/{project_id}/retry 接口，可以传入新的需求进行重试。",
            "category": "项目管理"
        },
        {
            "question": "WebSocket 连接需要认证吗？",
            "answer": "是的。WebSocket 连接后需要发送认证消息，格式为：{'type': 'auth', 'token': 'your_token'}。",
            "category": "WebSocket"
        },
        {
            "question": "如何查看 Agent 工作进度？",
            "answer": "通过 WebSocket 连接，系统会实时推送 Agent 的状态更新。也可以通过 GET /api/projects/{project_id} 查询项目进度。",
            "category": "实时更新"
        },
        {
            "question": "请求频率限制是多少？",
            "answer": "每个 IP 每分钟最多 100 个请求。超过限制会返回 429 状态码。",
            "category": "限制"
        },
        {
            "question": "如何处理请求超时？",
            "answer": "默认请求超时时间为 60 秒。如果任务需要更长时间，建议使用 WebSocket 获取实时进度。",
            "category": "错误处理"
        }
    ]

    return {
        "status": "success",
        "faq": faq,
        "total": len(faq)
    }


# ========== API 错误码 ==========

@router.get("/error-codes")
async def get_error_codes():
    """
    获取 API 错误码

    Returns:
        错误码列表
    """
    error_codes = {
        "HTTP_400_BAD_REQUEST": {
            "code": 400,
            "message": "Bad Request",
            "description": "请求参数错误或格式不正确"
        },
        "HTTP_401_UNAUTHORIZED": {
            "code": 401,
            "message": "Unauthorized",
            "description": "未认证或 Token 无效"
        },
        "HTTP_403_FORBIDDEN": {
            "code": 403,
            "message": "Forbidden",
            "description": "没有权限访问该资源"
        },
        "HTTP_404_NOT_FOUND": {
            "code": 404,
            "message": "Not Found",
            "description": "请求的资源不存在"
        },
        "HTTP_429_TOO_MANY_REQUESTS": {
            "code": 429,
            "message": "Too Many Requests",
            "description": "请求过于频繁，请稍后再试"
        },
        "HTTP_500_INTERNAL_SERVER_ERROR": {
            "code": 500,
            "message": "Internal Server Error",
            "description": "服务器内部错误"
        },
        "HTTP_503_SERVICE_UNAVAILABLE": {
            "code": 503,
            "message": "Service Unavailable",
            "description": "服务暂时不可用"
        },
        # 业务错误码
        "ERROR_PROJECT_NOT_FOUND": {
            "code": 1001,
            "message": "Project Not Found",
            "description": "项目不存在"
        },
        "ERROR_PROJECT_EXISTS": {
            "code": 1002,
            "message": "Project Already Exists",
            "description": "项目已存在"
        },
        "ERROR_AGENT_FAILED": {
            "code": 2001,
            "message": "Agent Execution Failed",
            "description": "Agent 执行失败"
        },
        "ERROR_LLM_REQUEST_FAILED": {
            "code": 3001,
            "message": "LLM Request Failed",
            "description": "LLM 请求失败"
        },
    }

    return {
        "status": "success",
        "error_codes": error_codes
    }
