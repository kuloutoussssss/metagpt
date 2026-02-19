"""
对话路由
处理多轮对话相关的API端点
"""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import Optional, List
from pydantic import BaseModel

from agents.conversation_manager import get_conversation_manager, MessageRole, ConversationState


router = APIRouter(prefix="/conversations", tags=["对话"])


class ConversationRequest(BaseModel):
    """对话请求"""
    project_id: str
    user_id: str
    agent_name: str


class MessageRequest(BaseModel):
    """消息请求"""
    session_id: str
    content: str
    metadata: dict = None


class OptimizationRequest(BaseModel):
    """优化请求"""
    session_id: str
    feedback: str


class ConversationCompleteRequest(BaseModel):
    """完成对话请求"""
    session_id: str
    summary: str = ""


class ConversationCancelRequest(BaseModel):
    """取消对话请求"""
    session_id: str
    reason: str = ""


@router.post("/start")
async def start_conversation(request: ConversationRequest):
    """开始新的对话会话"""
    conv_manager = get_conversation_manager()

    session_id = conv_manager.create_session(
        project_id=request.project_id,
        user_id=request.user_id,
        agent_name=request.agent_name
    )

    return {
        "session_id": session_id,
        "project_id": request.project_id,
        "agent_name": request.agent_name,
        "status": "started"
    }


@router.post("/messages")
async def send_message(request: MessageRequest):
    """发送消息到对话会话"""
    conv_manager = get_conversation_manager()

    message = await conv_manager.add_message(
        session_id=request.session_id,
        role=MessageRole.USER,
        content=request.content,
        metadata=request.metadata
    )

    if not message:
        raise HTTPException(status_code=404, detail="会话不存在")

    return {
        "message_id": message.message_id,
        "session_id": request.session_id,
        "role": message.role.value,
        "content": message.content,
        "timestamp": message.timestamp.isoformat()
    }


@router.post("/optimize")
async def optimize_response(request: OptimizationRequest):
    """根据反馈优化响应"""
    conv_manager = get_conversation_manager()

    result = await conv_manager.optimize_response(
        session_id=request.session_id,
        feedback=request.feedback
    )

    if not result:
        raise HTTPException(status_code=404, detail="会话不存在")

    return result


@router.get("/{session_id}")
async def get_conversation(session_id: str):
    """获取对话会话信息"""
    conv_manager = get_conversation_manager()

    session = conv_manager.get_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    return session.to_dict()


@router.get("/{session_id}/context")
async def get_conversation_context(session_id: str, max_messages: int = 10):
    """获取对话上下文"""
    conv_manager = get_conversation_manager()

    context = await conv_manager.get_conversation_context(
        session_id=session_id,
        max_messages=max_messages
    )

    return {
        "session_id": session_id,
        "context": context
    }


@router.post("/complete")
async def complete_conversation(request: ConversationCompleteRequest):
    """完成对话会话"""
    conv_manager = get_conversation_manager()

    success = await conv_manager.complete_session(
        session_id=request.session_id,
        summary=request.summary
    )

    if not success:
        raise HTTPException(status_code=404, detail="会话不存在")

    return {
        "session_id": request.session_id,
        "status": "completed"
    }


@router.post("/cancel")
async def cancel_conversation(request: ConversationCancelRequest):
    """取消对话会话"""
    conv_manager = get_conversation_manager()

    success = await conv_manager.cancel_session(
        session_id=request.session_id,
        reason=request.reason
    )

    if not success:
        raise HTTPException(status_code=404, detail="会话不存在")

    return {
        "session_id": request.session_id,
        "status": "cancelled"
    }


@router.get("/active/{user_id}")
async def get_active_conversations(user_id: str):
    """获取用户的活动对话"""
    conv_manager = get_conversation_manager()

    sessions = conv_manager.get_active_sessions(user_id=user_id)

    return {
        "user_id": user_id,
        "sessions": [session.to_dict() for session in sessions]
    }


@router.get("/history/{user_id}")
async def get_conversation_history(user_id: str, limit: int = 10):
    """获取用户的对话历史"""
    conv_manager = get_conversation_manager()

    sessions = conv_manager.get_session_history(user_id=user_id, limit=limit)

    return {
        "user_id": user_id,
        "sessions": [session.to_dict() for session in sessions]
    }


@router.websocket("/ws/{session_id}")
async def conversation_websocket(websocket: WebSocket, session_id: str):
    """WebSocket端点用于实时对话"""
    await websocket.accept()

    conv_manager = get_conversation_manager()
    session = conv_manager.get_session(session_id)

    if not session:
        await websocket.close(code=4004, reason="会话不存在")
        return

    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_json()

            message_type = data.get("type")

            if message_type == "message":
                # 处理用户消息
                message = await conv_manager.add_message(
                    session_id=session_id,
                    role=MessageRole.USER,
                    content=data.get("content", ""),
                    metadata=data.get("metadata")
                )

                # 发送确认
                await websocket.send_json({
                    "type": "message_received",
                    "message_id": message.message_id,
                    "timestamp": message.timestamp.isoformat()
                })

                # 这里可以触发Agent响应
                # TODO: 实现Agent响应逻辑

            elif message_type == "optimize":
                # 处理优化请求
                result = await conv_manager.optimize_response(
                    session_id=session_id,
                    feedback=data.get("feedback", "")
                )

                await websocket.send_json({
                    "type": "optimization_started",
                    "optimization_count": result["optimization_count"]
                })

                # 这里可以触发Agent生成优化后的响应
                # TODO: 实现优化响应逻辑

            elif message_type == "complete":
                # 完成对话
                await conv_manager.complete_session(
                    session_id=session_id,
                    summary=data.get("summary", "")
                )

                await websocket.send_json({
                    "type": "conversation_completed",
                    "session_id": session_id
                })

                break

    except WebSocketDisconnect:
        print(f"[Conversation] WebSocket断开: {session_id}")
    except Exception as e:
        print(f"[Conversation] WebSocket错误: {e}")
        await websocket.close(code=4000, reason="服务器错误")
