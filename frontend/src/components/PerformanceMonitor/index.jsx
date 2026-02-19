/**
 * 性能监控组件
 * 用于监控应用性能指标
 */
import React, { useEffect, useState, useRef } from 'react';

const PerformanceMonitor = ({ visible = false, enabled = false, reportInterval = 5000, onClose }) => {
  const [metrics, setMetrics] = useState({
    fps: 0,
    memory: 0,
    renderTime: 0
  });
  const [isVisible, setIsVisible] = useState(visible || enabled);

  // 当 visible prop 改变时，同步更新 isVisible 状态
  useEffect(() => {
    setIsVisible(visible || enabled);
  }, [visible, enabled]);
  const frameCountRef = useRef(0);
  const lastTimeRef = useRef(Date.now());
  const renderStartRef = useRef(Date.now());

  // FPS 计算
  useEffect(() => {
    if (!isVisible) return;

    const interval = setInterval(() => {
      const now = Date.now();
      const delta = now - lastTimeRef.current;
      const fps = Math.round((frameCountRef.current / delta) * 1000);

      setMetrics(prev => ({ ...prev, fps }));

      frameCountRef.current = 0;
      lastTimeRef.current = now;

      // 内存监控 (如果支持)
      if (performance.memory) {
        const memoryMB = Math.round(performance.memory.usedJSHeapSize / 1048576);
        setMetrics(prev => ({ ...prev, memory: memoryMB }));
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [isVisible]);

  // 帧计数
  useEffect(() => {
    if (!isVisible) return;

    const animate = () => {
      frameCountRef.current++;
      requestAnimationFrame(animate);
    };
    animate();
  }, [visible]);

  // 渲染时间计算
  useEffect(() => {
    renderStartRef.current = Date.now();
    const renderTime = Date.now() - renderStartRef.current;
    if (renderTime > 0) {
      setMetrics(prev => ({ ...prev, renderTime }));
    }
  });

  // 切换显示
  const toggleVisibility = () => {
    const newValue = !isVisible;
    setIsVisible(newValue);
    // 如果有 onClose 回调，也调用它
    if (!newValue && onClose) {
      onClose();
    }
  };

  // 快捷键支持 (Ctrl/Cmd + Shift + P)
  useEffect(() => {
    const handleKeyPress = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'P') {
        e.preventDefault();
        toggleVisibility();
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, []);

  if (!isVisible) {
    return (
      <button
        onClick={toggleVisibility}
        style={{
          position: 'fixed',
          bottom: '20px',
          right: '20px',
          padding: '8px 16px',
          backgroundColor: '#3b82f6',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: 'pointer',
          zIndex: 9999,
          opacity: 0.5,
          transition: 'opacity 0.3s'
        }}
        onMouseEnter={(e) => e.target.style.opacity = '1'}
        onMouseLeave={(e) => e.target.style.opacity = '0.5'}
      >
        📊 性能
      </button>
    );
  }

  const getFpsColor = (fps) => {
    if (fps >= 55) return '#10b981'; // 绿色
    if (fps >= 30) return '#f59e0b'; // 黄色
    return '#ef4444'; // 红色
  };

  const getMemoryColor = (memory) => {
    if (memory < 100) return '#10b981';
    if (memory < 200) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div
      style={{
        position: 'fixed',
        bottom: '20px',
        right: '20px',
        width: '200px',
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        color: 'white',
        padding: '12px',
        borderRadius: '8px',
        fontFamily: 'monospace',
        fontSize: '12px',
        zIndex: 9999,
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.3)'
      }}
    >
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '8px',
          borderBottom: '1px solid rgba(255, 255, 255, 0.2)',
          paddingBottom: '4px'
        }}
      >
        <span>📊 性能监控</span>
        <button
          onClick={toggleVisibility}
          style={{
            background: 'none',
            border: 'none',
            color: 'white',
            cursor: 'pointer',
            fontSize: '16px'
          }}
        >
          ×
        </button>
      </div>

      <div style={{ marginBottom: '8px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <span>FPS:</span>
          <span style={{ color: getFpsColor(metrics.fps), fontWeight: 'bold' }}>
            {metrics.fps}
          </span>
        </div>
        <div
          style={{
            width: '100%',
            height: '4px',
            backgroundColor: 'rgba(255, 255, 255, 0.2)',
            marginTop: '4px',
            borderRadius: '2px'
          }}
        >
          <div
            style={{
              width: `${Math.min(metrics.fps, 60) / 60 * 100}%`,
              height: '100%',
              backgroundColor: getFpsColor(metrics.fps),
              borderRadius: '2px',
              transition: 'width 0.3s, background-color 0.3s'
            }}
          />
        </div>
      </div>

      {performance.memory && (
        <div style={{ marginBottom: '8px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span>内存:</span>
            <span style={{ color: getMemoryColor(metrics.memory), fontWeight: 'bold' }}>
              {metrics.memory} MB
            </span>
          </div>
          <div
            style={{
              width: '100%',
              height: '4px',
              backgroundColor: 'rgba(255, 255, 255, 0.2)',
              marginTop: '4px',
              borderRadius: '2px'
            }}
          >
            <div
              style={{
                width: `${Math.min(metrics.memory / 500, 1) * 100}%`,
                height: '100%',
                backgroundColor: getMemoryColor(metrics.memory),
                borderRadius: '2px',
                transition: 'width 0.3s, background-color 0.3s'
              }}
            />
          </div>
        </div>
      )}

      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <span>渲染时间:</span>
          <span>{metrics.renderTime} ms</span>
        </div>
      </div>

      <div
        style={{
          marginTop: '8px',
          paddingTop: '8px',
          borderTop: '1px solid rgba(255, 255, 255, 0.2)',
          fontSize: '10px',
          color: '#9ca3af',
          textAlign: 'center'
        }}
      >
        快捷键: Ctrl+Shift+P
      </div>
    </div>
  );
};

export default PerformanceMonitor;
