"""路由模块"""
from fastapi import APIRouter
from .projects import router as projects_router
from .tasks import router as tasks_router
from .config import router as config_router, llm_router
from .templates import router as templates_router
from .cache import router as cache_router
from .audit import router as audit_router
from .health import router as health_router
from .conversation import router as conversation_router
from .security import router as security_router
from .search import router as search_router
from .knowledge import router as knowledge_router
from .collaboration import router as collaboration_router
from .recommendation import router as recommendation_router
from .meetings import router as meetings_router

__all__ = [
    "projects_router",
    "tasks_router",
    "config_router",
    "llm_router",
    "templates_router",
    "cache_router",
    "audit_router",
    "health_router",
    "conversation_router",
    "security_router",
    "search_router",
    "knowledge_router",
    "collaboration_router",
    "recommendation_router",
    "meetings_router"
]
