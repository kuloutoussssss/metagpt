/**
 * 工具函数类型定义
 */

// ============================================
// 防抖和节流
// ============================================

export interface DebounceOptions {
  leading?: boolean;
  trailing?: boolean;
  maxWait?: number;
}

export interface ThrottleOptions {
  leading?: boolean;
  trailing?: boolean;
}

// ============================================
// 格式化函数
// ============================================

export interface DateFormatterOptions {
  format?: 'short' | 'long' | 'full';
  locale?: string;
  includeTime?: boolean;
}

export interface NumberFormatterOptions {
  decimals?: number;
  thousandsSeparator?: string;
  suffix?: string;
  prefix?: string;
}

// ============================================
// 验证规则
// ============================================

export interface ValidationRule {
  validate: (value: any) => boolean | string;
  message?: string;
}

export interface ValidationSchema {
  [key: string]: ValidationRule | ValidationRule[];
}

export interface ValidationResult {
  valid: boolean;
  errors: Record<string, string[]>;
}

// ============================================
// 网络请求
// ============================================

export interface RequestConfig {
  timeout?: number;
  retries?: number;
  retryDelay?: number;
  headers?: Record<string, string>;
}

export interface RequestError {
  message: string;
  code?: string;
  status?: number;
  details?: any;
}

// ============================================
// 本地存储
// ============================================

export interface StorageOptions {
  prefix?: string;
  ttl?: number; // Time to live in milliseconds
}

// ============================================
// 导出
// ============================================

export type {
  DebounceOptions,
  ThrottleOptions,
  DateFormatterOptions,
  NumberFormatterOptions,
  ValidationRule,
  ValidationSchema,
  ValidationResult,
  RequestConfig,
  RequestError,
  StorageOptions,
};
