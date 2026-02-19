/**
 * 虚拟日志列表组件
 * 用于显示大量日志条目
 */
import React from 'react';
import PropTypes from 'prop-types';
import VirtualList from './index';

const VirtualLogList = ({ logs, onLogClick }) => {
  const renderLogItem = (log, index) => {
    const levelColors = {
      info: '#3b82f6',
      warning: '#f59e0b',
      error: '#ef4444',
      success: '#10b981',
      debug: '#6b7280'
    };

    const levelColor = levelColors[log.level] || '#6b7280';

    return (
      <div
        onClick={() => onLogClick && onLogClick(log)}
        style={{
          padding: '8px 12px',
          borderBottom: '1px solid #e5e7eb',
          cursor: onLogClick ? 'pointer' : 'default',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          backgroundColor: index % 2 === 0 ? '#f9fafb' : '#ffffff',
          ':hover': {
            backgroundColor: '#f3f4f6'
          }
        }}
      >
        <span
          style={{
            width: '60px',
            fontSize: '12px',
            fontWeight: 'bold',
            color: levelColor,
            textTransform: 'uppercase'
          }}
        >
          {log.level}
        </span>
        <span
          style={{
            flex: 1,
            fontSize: '13px',
            color: '#374151',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}
        >
          {log.message}
        </span>
        <span
          style={{
            fontSize: '11px',
            color: '#9ca3af',
            minWidth: '150px'
          }}
        >
          {log.timestamp}
        </span>
      </div>
    );
  };

  return (
    <VirtualList
      items={logs}
      renderItem={renderLogItem}
      itemHeight={40}
      containerHeight={400}
      overscan={5}
    />
  );
};

VirtualLogList.propTypes = {
  logs: PropTypes.arrayOf(
    PropTypes.shape({
      level: PropTypes.string,
      message: PropTypes.string,
      timestamp: PropTypes.string
    })
  ).isRequired,
  onLogClick: PropTypes.func
};

export default VirtualLogList;
