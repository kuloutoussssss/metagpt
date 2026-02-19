/**
 * 用户行为分析系统
 * 收集和分析用户交互数据
 */

// ============================================
// 配置
// ============================================

const CONFIG = {
  enabled: true,
  endpoint: '/api/v1/analytics/events',
  sessionTimeout: 30 * 60 * 1000, // 30分钟
  maxEventsPerBatch: 50,
  batchTimeout: 10000, // 10秒
};

// ============================================
// 会话管理
// ============================================

class SessionManager {
  constructor() {
    this.sessionId = this.generateSessionId();
    this.startTime = Date.now();
    this.lastActivity = Date.now();
    this.pageViews = 0;
    
    this.init();
  }
  
  generateSessionId() {
    return 'session_' + Math.random().toString(36).substr(2, 9);
  }
  
  init() {
    // 检查是否有现有会话
    const stored = localStorage.getItem('analytics_session');
    if (stored) {
      const data = JSON.parse(stored);
      if (Date.now() - data.lastActivity < CONFIG.sessionTimeout) {
        this.sessionId = data.sessionId;
        this.startTime = data.startTime;
        this.lastActivity = data.lastActivity;
        this.pageViews = data.pageViews;
      }
    }
    
    // 监听活动
    this.startActivityTracking();
  }
  
  startActivityTracking() {
    ['mousedown', 'keydown', 'scroll', 'touchstart'].forEach(event => {
      document.addEventListener(event, () => {
        this.lastActivity = Date.now();
        this.saveSession();
      }, { passive: true });
    });
  }
  
  saveSession() {
    localStorage.setItem('analytics_session', JSON.stringify({
      sessionId: this.sessionId,
      startTime: this.startTime,
      lastActivity: this.lastActivity,
      pageViews: this.pageViews,
    }));
  }
  
  trackPageView() {
    this.pageViews++;
    this.saveSession();
  }
  
  getSessionData() {
    return {
      sessionId: this.sessionId,
      duration: Date.now() - this.startTime,
      pageViews: this.pageViews,
      lastActivity: this.lastActivity,
    };
  }
}

const session = new SessionManager();

// ============================================
// 事件队列
// ============================================

class EventQueue {
  constructor() {
    this.queue = [];
    this.batchTimeout = null;
  }
  
  add(event) {
    this.queue.push({
      ...event,
      timestamp: Date.now(),
      ...session.getSessionData(),
      url: window.location.href,
      userAgent: navigator.userAgent,
      viewport: {
        width: window.innerWidth,
        height: window.innerHeight,
      },
    });
    
    if (this.queue.length >= CONFIG.maxEventsPerBatch) {
      this.flush();
    } else {
      this.scheduleFlush();
    }
  }
  
  scheduleFlush() {
    if (this.batchTimeout) {
      clearTimeout(this.batchTimeout);
    }
    this.batchTimeout = setTimeout(() => {
      this.flush();
    }, CONFIG.batchTimeout);
  }
  
  async flush() {
    if (this.queue.length === 0) return;
    
    if (this.batchTimeout) {
      clearTimeout(this.batchTimeout);
      this.batchTimeout = null;
    }
    
    const batch = [...this.queue];
    this.queue = [];
    
    try {
      await fetch(CONFIG.endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ events: batch }),
        keepalive: true,
      });
    } catch (error) {
      console.error('Failed to send analytics:', error);
      this.queue.unshift(...batch);
    }
  }
}

const eventQueue = new EventQueue();

// ============================================
// 事件追踪
// ============================================

/**
 * 追踪页面浏览
 */
export function trackPageView(pathname, title) {
  session.trackPageView();
  
  eventQueue.add({
    type: 'page_view',
    pathname,
    title,
  });
}

/**
 * 追踪按钮点击
 */
export function trackButtonClick(buttonName, context = {}) {
  eventQueue.add({
    type: 'button_click',
    buttonName,
    ...context,
  });
}

/**
 * 追踪表单提交
 */
export function trackFormSubmit(formName, data = {}) {
  eventQueue.add({
    type: 'form_submit',
    formName,
    // 不发送敏感数据
    fields: Object.keys(data),
  });
}

/**
 * 追踪 API 调用
 */
export function trackApiCall(apiEndpoint, method, duration, success = true) {
  eventQueue.add({
    type: 'api_call',
    apiEndpoint,
    method,
    duration,
    success,
  });
}

/**
 * 追踪错误
 */
export function trackError(error, context = {}) {
  eventQueue.add({
    type: 'error',
    errorMessage: error.message || String(error),
    errorStack: error.stack,
    ...context,
  });
}

/**
 * 追踪功能使用
 */
export function trackFeatureUse(featureName, details = {}) {
  eventQueue.add({
    type: 'feature_use',
    featureName,
    ...details,
  });
}

/**
 * 追踪性能指标
 */
export function trackPerformance(metricName, value) {
  eventQueue.add({
    type: 'performance',
    metricName,
    value,
  });
}

// ============================================
// 热图追踪
// ============================================

class HeatmapTracker {
  constructor() {
    this.enabled = false;
    this.clicks = [];
    this.moves = [];
    this.throttleMove = this.throttle(this.trackMove.bind(this), 100);
  }
  
  enable() {
    this.enabled = true;
    document.addEventListener('click', this.handleClick.bind(this), true);
    document.addEventListener('mousemove', this.throttleMove, { passive: true });
  }
  
  disable() {
    this.enabled = false;
    document.removeEventListener('click', this.handleClick.bind(this), true);
    document.removeEventListener('mousemove', this.throttleMove);
  }
  
  handleClick(e) {
    if (!this.enabled) return;
    
    this.clicks.push({
      x: e.clientX,
      y: e.clientY,
      element: this.getElementSelector(e.target),
      timestamp: Date.now(),
    });
    
    // 发送点击数据
    if (this.clicks.length >= 10) {
      this.sendClicks();
    }
  }
  
  trackMove(e) {
    if (!this.enabled) return;
    
    this.moves.push({
      x: e.clientX,
      y: e.clientY,
      timestamp: Date.now(),
    });
    
    // 限制移动点数量
    if (this.moves.length > 1000) {
      this.moves = this.moves.slice(-500);
    }
  }
  
  sendClicks() {
    if (this.clicks.length === 0) return;
    
    eventQueue.add({
      type: 'heatmap_clicks',
      data: [...this.clicks],
    });
    
    this.clicks = [];
  }
  
  getElementSelector(element) {
    if (!element || element === document) return 'document';
    
    const selector = [];
    while (element && element !== document) {
      if (element.id) {
        selector.unshift(`#${element.id}`);
        break;
      }
      selector.unshift(element.tagName.toLowerCase());
      element = element.parentElement;
    }
    
    return selector.join(' > ');
  }
  
  throttle(func, limit) {
    let inThrottle;
    return function(...args) {
      if (!inThrottle) {
        func.apply(this, args);
        inThrottle = true;
        setTimeout(() => (inThrottle = false), limit);
      }
    };
  }
}

const heatmapTracker = new HeatmapTracker();

/**
 * 启用热图追踪
 */
export function enableHeatmap() {
  heatmapTracker.enable();
}

/**
 * 禁用热图追踪
 */
export function disableHeatmap() {
  heatmapTracker.disable();
}

// ============================================
// 漏斗分析
// ============================================

class FunnelTracker {
  constructor() {
    this.funnels = new Map();
  }
  
  defineFunnel(name, steps) {
    this.funnels.set(name, {
      name,
      steps,
      currentStep: 0,
      completed: false,
      startTime: Date.now(),
    });
  }
  
  trackFunnelStep(funnelName, stepName) {
    const funnel = this.funnels.get(funnelName);
    if (!funnel) return;
    
    const stepIndex = funnel.steps.indexOf(stepName);
    if (stepIndex === -1) return;
    
    funnel.currentStep = Math.max(funnel.currentStep, stepIndex);
    
    if (funnel.currentStep === funnel.steps.length - 1) {
      funnel.completed = true;
      funnel.completedTime = Date.now();
      
      // 发送完成事件
      eventQueue.add({
        type: 'funnel_complete',
        funnelName,
        duration: funnel.completedTime - funnel.startTime,
      });
    }
    
    // 发送步骤事件
    eventQueue.add({
      type: 'funnel_step',
      funnelName,
      stepName,
      stepIndex,
    });
  }
  
  getFunnelProgress(funnelName) {
    const funnel = this.funnels.get(funnelName);
    if (!funnel) return null;
    
    return {
      currentStep: funnel.steps[funnel.currentStep],
      progress: (funnel.currentStep + 1) / funnel.steps.length * 100,
      completed: funnel.completed,
    };
  }
}

const funnelTracker = new FunnelTracker();

/**
 * 定义转化漏斗
 */
export function defineFunnel(name, steps) {
  funnelTracker.defineFunnel(name, steps);
}

/**
 * 追踪漏斗步骤
 */
export function trackFunnelStep(funnelName, stepName) {
  funnelTracker.trackFunnelStep(funnelName, stepName);
}

/**
 * 获取漏斗进度
 */
export function getFunnelProgress(funnelName) {
  return funnelTracker.getFunnelProgress(funnelName);
}

// ============================================
// 初始化
// ============================================

export function initAnalytics(config = {}) {
  Object.assign(CONFIG, config);
  
  if (!CONFIG.enabled) {
    console.log('Analytics disabled');
    return;
  }
  
  // 初始化页面浏览
  trackPageView(window.location.pathname, document.title);
  
  // 监听路由变化
  const originalPushState = history.pushState;
  history.pushState = function(...args) {
    originalPushState.apply(this, args);
    trackPageView(window.location.pathname, document.title);
  };
  
  // 监听页面卸载
  window.addEventListener('beforeunload', () => {
    eventQueue.flush();
  });
  
  // 全局错误追踪
  window.addEventListener('error', (e) => {
    trackError(e.error, {
      message: e.message,
      filename: e.filename,
      lineno: e.lineno,
    });
  });
  
  console.log('Analytics initialized');
}

// ============================================
// 导出
// ============================================

export default {
  initAnalytics,
  trackPageView,
  trackButtonClick,
  trackFormSubmit,
  trackApiCall,
  trackError,
  trackFeatureUse,
  trackPerformance,
  enableHeatmap,
  disableHeatmap,
  defineFunnel,
  trackFunnelStep,
  getFunnelProgress,
};
