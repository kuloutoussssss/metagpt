// API 端点常量

// 项目相关
export const API = {
  // 项目管理
  PROJECTS: '/api/projects',
  PROJECT_DETAIL: (id) => `/api/projects/${id}`,
  PROJECT_TASKS: (id) => `/api/projects/${id}/tasks`,
  PROJECT_LOGS: (id) => `/api/projects/${id}/logs`,
  PROJECT_RESUME: (id) => `/api/projects/${id}/resume`,
  PROJECT_REQUIREMENT: (id) => `/api/projects/${id}/requirement`,
  PROJECT_LOGS_CLEANUP: '/api/projects/logs/cleanup',

  // 任务相关
  TASKS: '/api/tasks',
  TASK_DETAIL: (id) => `/api/tasks/${id}`,
  TASK_PAUSE: (id) => `/api/tasks/${id}/pause`,
  TASK_RESUME: (id) => `/api/tasks/${id}/resume`,
  TASK_DELETE: (id) => `/api/tasks/${id}`,

  // 知识库
  KNOWLEDGE: '/api/knowledge',
  KNOWLEDGE_SEARCH: '/api/knowledge/search',

  // 用户管理
  USERS: '/api/users',
  USER_PROFILE: '/api/users/profile',

  // 配置
  CONFIG: '/api/config',
  LLM_PROVIDERS: '/api/llm/providers',
  LLM_TEST: '/api/llm/test',

  // 模板
  TEMPLATES: '/api/templates',
  TEMPLATE_DETAIL: (id) => `/api/templates/${id}`,

  // 缓存
  CACHE: '/api/cache',
  CACHE_STATS: '/api/cache/stats',
  CACHE_CLEAR: '/api/cache/clear',
  CACHE_AUDIT: '/api/cache/audit'
}

// WebSocket 端点
export const WS_ENDPOINT = '/ws'
export const getProjectWSUrl = (projectId) => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  return `${protocol}//${host}/ws?project_id=${projectId}`
}
