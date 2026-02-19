/**
 * 日志控制台组件
 * 显示日志、过滤、统计
 */
import React, { useCallback, useRef, useEffect } from 'react';
import { Card, Tag, Space, Empty, Button } from 'antd';
import { 
  UnorderedListOutlined, 
  CheckCircleOutlined, 
  BugOutlined, 
  ClockCircleOutlined, 
  SyncOutlined, 
  ClearOutlined 
} from '@ant-design/icons';
import { useI18n } from '../../contexts/I18nContext';

const LogConsole = ({ logs = [], onClear, autoScroll = true }) => {
  const { t } = useI18n();
  const logsRef = useRef(null);

  // 自动滚动到底部
  useEffect(() => {
    if (autoScroll && logsRef.current) {
      logsRef.current.scrollTop = logsRef.current.scrollHeight;
    }
  }, [logs, autoScroll]);

  // 获取日志图标
  const getLogIcon = (type) => {
    switch (type) {
      case 'success':
        return <CheckCircleOutlined style={{ marginRight: 4 }} />;
      case 'error':
        return <BugOutlined style={{ marginRight: 4 }} />;
      case 'warning':
        return <ClockCircleOutlined style={{ marginRight: 4 }} />;
      case 'progress':
        return <SyncOutlined spin style={{ marginRight: 4 }} />;
      default:
        return <UnorderedListOutlined style={{ marginRight: 4 }} />;
    }
  };

  // 清除日志
  const handleClear = useCallback(() => {
    if (onClear) {
      onClear();
    }
  }, [onClear]);

  return (
    <Card
      title={
        <Space>
          <UnorderedListOutlined />
          <span>{t('logConsole.title')}</span>
          {logs.length > 0 && (
            <Tag color="blue">{logs.length} {t('logConsole.logs')}</Tag>
          )}
          {logs.length > 0 && (
            <Space size="small">
              <Tag color="success">{logs.filter(l => l.type === 'success').length} {t('logConsole.success')}</Tag>
              <Tag color="info">{logs.filter(l => l.type === 'info').length} {t('logConsole.info')}</Tag>
              <Tag color="warning">{logs.filter(l => l.type === 'warning').length} {t('logConsole.warning')}</Tag>
              <Tag color="error">{logs.filter(l => l.type === 'error').length} {t('logConsole.error')}</Tag>
            </Space>
          )}
          {logs.length > 0 && (
            <Button
              type="text"
              size="small"
              icon={<ClearOutlined />}
              onClick={handleClear}
            >
              {t('logConsole.clear')}
            </Button>
          )}
        </Space>
      }
      style={{ marginTop: 24 }}
    >
      {logs.length === 0 ? (
        <Empty description={t('logConsole.noLogs')} image={Empty.PRESENTED_IMAGE_SIMPLE} />
      ) : (
        <div
          className="log-console"
          ref={logsRef}
        >
          {logs.map((log, index) => (
            <div key={index} className={`log-entry ${log.type}`}>
              <span style={{ opacity: 0.7, marginRight: 8 }}>[{log.timestamp}]</span>
              {getLogIcon(log.type)}
              <span>{log.message}</span>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
};

export default LogConsole;
