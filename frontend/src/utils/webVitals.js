/**
 * Web Vitals 性能监控
 * 监控 Core Web Vitals 指标
 */

import { onCLS, onFID, onLCP, onFCP, onTTFB, onINP } from 'web-vitals';

// ============================================
// 配置
// ============================================

const CONFIG = {
  enabled: true,
  sampleRate: 0.1, // 10% 采样率
  endpoint: '/api/v1/analytics/web-vitals',
  batchTimeout: 5000, // 5秒批量上报
  maxBatchSize: 10,
};

// ============================================
// 状态管理
// ============================================

let metricsBatch = [];
let batchTimeout = null;

// ============================================
// 指标处理
// ============================================

/**
 * 处理指标
 */
function handleMetric(metric) {
  if (!CONFIG.enabled) return;

  // 采样
  if (Math.random() > CONFIG.sampleRate) return;

  const metricData = {
    name: metric.name,
    value: metric.value,
    id: metric.id,
    delta: metric.delta,
    rating: metric.rating,
    navigationType: metric.navigationType,
    url: window.location.href,
    timestamp: Date.now(),
    userAgent: navigator.userAgent,
    // 页面信息
    pageLoad: performance.timing.loadEventEnd - performance.timing.navigationStart,
    domReady: performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart,
  };

  metricsBatch.push(metricData);

  // 检查是否需要立即上报
  if (metricsBatch.length >= CONFIG.maxBatchSize) {
    sendMetrics();
  } else {
    scheduleBatchSend();
  }
}

/**
 * 计划批量发送
 */
function scheduleBatchSend() {
  if (batchTimeout) {
    clearTimeout(batchTimeout);
  }
  batchTimeout = setTimeout(() => {
    sendMetrics();
  }, CONFIG.batchTimeout);
}

/**
 * 发送指标
 */
async function sendMetrics() {
  if (metricsBatch.length === 0) return;

  if (batchTimeout) {
    clearTimeout(batchTimeout);
    batchTimeout = null;
  }

  const batchToSend = [...metricsBatch];
  metricsBatch = [];

  try {
    await fetch(CONFIG.endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        metrics: batchToSend,
        timestamp: Date.now(),
      }),
      keepalive: true,
    });
  } catch (error) {
    console.error('Failed to send web vitals:', error);
    // 失败后重新加入队列
    metricsBatch.push(...batchToSend);
  }
}

// ============================================
// 指标阈值
// ============================================

const THRESHOLDS = {
  LCP: { good: 2500, needsImprovement: 4000 }, // 最大内容绘制 (ms)
  FID: { good: 100, needsImprovement: 300 },  // 首次输入延迟 (ms)
  CLS: { good: 0.1, needsImprovement: 0.25 },  // 累积布局偏移
  FCP: { good: 1800, needsImprovement: 3000 }, // 首次内容绘制 (ms)
  TTFB: { good: 800, needsImprovement: 1800 }, // 首字节时间 (ms)
  INP: { good: 200, needsImprovement: 500 },   // 交互到下一次绘制 (ms)
};

/**
 * 获取指标评级
 */
function getRating(name, value) {
  const threshold = THRESHOLDS[name];
  if (!threshold) return 'unknown';
  
  if (value <= threshold.good) return 'good';
  if (value <= threshold.needsImprovement) return 'needs-improvement';
  return 'poor';
}

// ============================================
// 性能分析
// ============================================

/**
 * 分析性能
 */
function analyzePerformance() {
  const perfData = performance.getEntriesByType('navigation')[0];
  
  return {
    // 页面加载时间
    pageLoadTime: perfData.loadEventEnd - perfData.navigationStart,
    
    // DNS 查询时间
    dnsTime: perfData.domainLookupEnd - perfData.domainLookupStart,
    
    // TCP 连接时间
    tcpTime: perfData.connectEnd - perfData.connectStart,
    
    // 请求时间
    requestTime: perfData.responseStart - perfData.requestStart,
    
    // 响应时间
    responseTime: perfData.responseEnd - perfData.responseStart,
    
    // DOM 解析时间
    domParseTime: perfData.domInteractive - perfData.domLoading,
    
    // DOM 准备时间
    domReadyTime: perfData.domContentLoadedEventEnd - perfData.navigationStart,
    
    // 资源加载
    resources: performance.getEntriesByType('resource').map(r => ({
      name: r.name,
      duration: r.duration,
      size: r.transferSize,
    })),
  };
}

/**
 * 获取资源统计
 */
function getResourceStats() {
  const resources = performance.getEntriesByType('resource');
  
  return {
    total: resources.length,
    byType: resources.reduce((acc, r) => {
      const type = r.initiatorType || 'other';
      acc[type] = (acc[type] || 0) + 1;
      return acc;
    }, {}),
    totalSize: resources.reduce((acc, r) => acc + (r.transferSize || 0), 0),
    slowResources: resources
      .filter(r => r.duration > 1000)
      .map(r => ({ name: r.name, duration: r.duration })),
  };
}

// ============================================
// 初始化
// ============================================

/**
 * 初始化 Web Vitals 监控
 */
export function initWebVitals(config = {}) {
  Object.assign(CONFIG, config);
  
  if (!CONFIG.enabled) {
    console.log('Web Vitals monitoring disabled');
    return;
  }

  // Core Web Vitals
  onCLS(handleMetric);  // Cumulative Layout Shift
  onFID(handleMetric); // First Input Delay
  onLCP(handleMetric); // Largest Contentful Paint
  
  // Other metrics
  onFCP(handleMetric); // First Contentful Paint
  onTTFB(handleMetric); // Time to First Byte
  onINP(handleMetric); // Interaction to Next Paint
  
  console.log('Web Vitals monitoring initialized');
}

/**
 * 获取实时性能数据
 */
export function getRealTimeMetrics() {
  return {
    vitals: {
      LCP: THRESHOLDS.LCP,
      FID: THRESHOLDS.FID,
      CLS: THRESHOLDS.CLS,
      FCP: THRESHOLDS.FCP,
      TTFB: THRESHOLDS.TTFB,
      INP: THRESHOLDS.INP,
    },
    performance: analyzePerformance(),
    resources: getResourceStats(),
  };
}

/**
 * 创建性能仪表板组件数据
 */
export function getPerformanceDashboardData() {
  const perf = analyzePerformance();
  const resources = getResourceStats();
  
  return {
    metrics: {
      pageLoadTime: {
        value: perf.pageLoadTime,
        unit: 'ms',
        good: perf.pageLoadTime < 3000,
      },
      domReadyTime: {
        value: perf.domReadyTime,
        unit: 'ms',
        good: perf.domReadyTime < 2000,
      },
      resourceCount: {
        value: resources.total,
        unit: '',
        good: resources.total < 100,
      },
      totalSize: {
        value: (resources.totalSize / 1024 / 1024).toFixed(2),
        unit: 'MB',
        good: resources.totalSize < 5 * 1024 * 1024,
      },
    },
    resources: resources,
    slowResources: resources.slowResources,
  };
}

// ============================================
// 导出
// ============================================

export default {
  initWebVitals,
  getRealTimeMetrics,
  getPerformanceDashboardData,
  THRESHOLDS,
};
