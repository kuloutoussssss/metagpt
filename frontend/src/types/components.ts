/**
 * 组件类型定义
 */

import { ReactNode } from 'react';

// ============================================
// 通用组件Props
// ============================================

export interface BaseProps {
  className?: string;
  id?: string;
  style?: React.CSSProperties;
  children?: ReactNode;
}

export interface ButtonProps extends BaseProps {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'small' | 'medium' | 'large';
  disabled?: boolean;
  loading?: boolean;
  onClick?: () => void;
}

export interface InputProps extends BaseProps {
  type?: string;
  value?: string | number;
  placeholder?: string;
  disabled?: boolean;
  readOnly?: boolean;
  error?: string;
  onChange?: (value: string | number) => void;
  onKeyDown?: (event: React.KeyboardEvent) => void;
}

export interface SelectProps<T = any> extends BaseProps {
  options: Array<{ value: T; label: string }>;
  value?: T;
  placeholder?: string;
  disabled?: boolean;
  onChange?: (value: T) => void;
}

export interface ModalProps {
  isOpen: boolean;
  title?: string;
  onClose: () => void;
  children?: ReactNode;
  size?: 'small' | 'medium' | 'large';
  showCloseButton?: boolean;
}

export interface ToastProps {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message?: string;
  duration?: number;
  onClose?: () => void;
}

export interface TabProps {
  id: string;
  label: string;
  icon?: ReactNode;
  disabled?: boolean;
}

export interface TabsProps {
  tabs: TabProps[];
  activeTab: string;
  onChange: (tabId: string) => void;
}

// ============================================
// 看板组件Props
// ============================================

export interface KanbanProps {
  projectId: string;
  tasks: Record<string, any[]>;
  onTaskMove?: (taskId: string, fromColumn: string, toColumn: string, newIndex: number) => void;
  onTaskUpdate?: (taskId: string, updates: any) => void;
}

export interface KanbanTaskProps {
  task: any;
  index: number;
  onEdit?: () => void;
  onDelete?: () => void;
}

// ============================================
// 进度追踪组件Props
// ============================================

export interface ProgressTrackerProps {
  projectId: string;
  websocket?: WebSocket;
  refreshInterval?: number;
}

export interface ProgressStatsProps {
  title: string;
  value: number | string;
  unit?: string;
  trend?: number;
  icon?: ReactNode;
}

// ============================================
// 代码编辑器组件Props
// ============================================

export interface CodeEditorProps extends BaseProps {
  value: string;
  onChange: (value: string) => void;
  language?: string;
  theme?: string;
  readOnly?: boolean;
  options?: Record<string, any>;
}

export interface CodeEditorFileTreeProps {
  files: Array<{
    name: string;
    path: string;
    type: 'file' | 'directory';
    children?: any[];
  }>;
  selectedFile?: string;
  onFileSelect?: (path: string) => void;
}

// ============================================
// 调试面板组件Props
// ============================================

export interface DebugPanelProps {
  isOpen: boolean;
  onToggle: () => void;
}

export interface LogEntryProps {
  type: 'info' | 'warn' | 'error' | 'debug';
  message: string;
  timestamp: number;
}

// ============================================
// 导出
// ============================================

export type {
  BaseProps,
  ButtonProps,
  InputProps,
  SelectProps,
  ModalProps,
  ToastProps,
  TabProps,
  TabsProps,
  KanbanProps,
  KanbanTaskProps,
  ProgressTrackerProps,
  ProgressStatsProps,
  CodeEditorProps,
  CodeEditorFileTreeProps,
  DebugPanelProps,
  LogEntryProps,
};
