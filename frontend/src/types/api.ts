/**
 * API 类型定义
 */

// ============================================
// 基础类型
// ============================================

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: any;
  };
}

export interface PaginationParams {
  page?: number;
  page_size?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// ============================================
// 用户类型
// ============================================

export interface User {
  id: string;
  username: string;
  email: string;
  role: 'admin' | 'developer' | 'viewer';
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  username: string;
  email: string;
  password: string;
  role?: 'admin' | 'developer' | 'viewer';
}

export interface UserUpdate {
  username?: string;
  email?: string;
  role?: 'admin' | 'developer' | 'viewer';
}

// ============================================
// 项目类型
// ============================================

export type ProjectStatus = 'planning' | 'in_progress' | 'completed' | 'archived';

export interface Project {
  id: string;
  name: string;
  description: string;
  status: ProjectStatus;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  name: string;
  description?: string;
  status?: ProjectStatus;
}

export interface ProjectUpdate {
  name?: string;
  description?: string;
  status?: ProjectStatus;
}

// ============================================
// 任务类型
// ============================================

export type TaskStatus = 'pending' | 'in_progress' | 'review' | 'completed' | 'failed';
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical';

export interface Task {
  id: string;
  project_id: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  assignee_id?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

export interface TaskCreate {
  project_id: string;
  title: string;
  description: string;
  status?: TaskStatus;
  priority?: TaskPriority;
  assignee_id?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  status?: TaskStatus;
  priority?: TaskPriority;
  assignee_id?: string;
}

// ============================================
// 文档类型
// ============================================

export type DocumentType = 'requirement' | 'architecture' | 'design' | 'code' | 'test' | 'documentation';

export interface Document {
  id: string;
  project_id: string;
  task_id?: string;
  doc_type: DocumentType;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentCreate {
  project_id: string;
  task_id?: string;
  doc_type: DocumentType;
  title: string;
  content: string;
}

// ============================================
// Agent 类型
// ============================================

export type AgentStatus = 'idle' | 'working' | 'error' | 'paused';

export interface Agent {
  id: string;
  project_id: string;
  name: string;
  role: string;
  status: AgentStatus;
  progress: number;
  created_at: string;
}

export interface AgentConfig {
  llm_model: string;
  temperature: number;
  max_tokens: number;
}

// ============================================
// WebSocket 消息类型
// ============================================

export type WebSocketMessageType =
  | 'agent_status_update'
  | 'task_update'
  | 'progress_update'
  | 'error'
  | 'notification';

export interface WebSocketMessage<T = any> {
  type: WebSocketMessageType;
  data?: T;
  timestamp: number;
  id?: string;
}

export interface AgentStatusUpdate {
  agent_id: string;
  status: AgentStatus;
  progress?: number;
  current_operation?: string;
}

export interface TaskUpdate {
  task_id: string;
  status?: TaskStatus;
  progress?: number;
  result?: any;
}

export interface ProgressUpdate {
  project_id: string;
  overall_progress: number;
  completed_tasks: number;
  total_tasks: number;
  current_stage: string;
}

// ============================================
// 代码编辑器类型
// ============================================

export interface CodeEditorFile {
  name: string;
  path: string;
  language: string;
  content: string;
  is_readonly?: boolean;
}

export interface CodeEditorOptions {
  theme?: string;
  fontSize?: number;
  minimap?: boolean;
  lineNumbers?: boolean;
  wordWrap?: 'off' | 'on' | 'wordWrapColumn' | 'bounded';
  autoSave?: boolean;
  autoSaveDelay?: number;
}

export interface CodeEditorCompletion {
  label: string;
  kind: 'function' | 'variable' | 'class' | 'keyword' | 'snippet';
  detail?: string;
  documentation?: string;
  insertText: string;
}

// ============================================
// 分析类型
// ============================================

export interface AnalyticsEvent {
  type: string;
  name?: string;
  value?: any;
  timestamp: number;
  properties?: Record<string, any>;
}

export interface WebVitalsMetric {
  name: 'CLS' | 'FID' | 'LCP' | 'FCP' | 'TTFB' | 'INP';
  value: number;
  id: string;
  delta: number;
  rating: 'good' | 'needs-improvement' | 'poor';
}

// ============================================
// Kanban 类型
// ============================================

export interface KanbanTask {
  id: string;
  title: string;
  description: string;
  priority: TaskPriority;
  assignee?: string;
  column_id: string;
  position: number;
}

export interface KanbanColumn {
  id: string;
  title: string;
  task_ids: string[];
  color?: string;
}

// ============================================
// 导出
// ============================================

export type {
  ApiResponse,
  PaginationParams,
  PaginatedResponse,
  User,
  UserCreate,
  UserUpdate,
  Project,
  ProjectCreate,
  ProjectUpdate,
  Task,
  TaskCreate,
  TaskUpdate,
  Document,
  DocumentCreate,
  Agent,
  AgentConfig,
  WebSocketMessage,
  AgentStatusUpdate,
  TaskUpdate as TaskUpdateMessage,
  ProgressUpdate,
  CodeEditorFile,
  CodeEditorOptions,
  CodeEditorCompletion,
  AnalyticsEvent,
  WebVitalsMetric,
  KanbanTask,
  KanbanColumn,
};

export type {
  ProjectStatus,
  TaskStatus,
  TaskPriority,
  DocumentType,
  AgentStatus,
  WebSocketMessageType,
};
