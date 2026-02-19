import React from 'react'
import { Space, Button, Badge } from 'antd'
import {
  PlayCircleOutlined,
  PauseCircleOutlined,
  StopOutlined,
  RedoOutlined,
  SettingOutlined,
  DownloadOutlined
} from '@ant-design/icons'

const MobileActionButtons = ({ 
  status, 
  onStart, 
  onPause, 
  onResume, 
  onStop, 
  onRetry,
  onSettings,
  onDownload
}) => {
  const isRunning = status === 'running'
  const isPaused = status === 'paused'
  const isStopped = status === 'stopped'

  return (
    <div style={{
      position: 'fixed',
      bottom: 0,
      left: 0,
      right: 0,
      background: 'white',
      padding: '12px 16px',
      borderTop: '1px solid #f0f0f0',
      zIndex: 1000
    }}>
      <Space size="middle" style={{ width: '100%', justifyContent: 'center' }}>
        {isStopped && (
          <Button
            type="primary"
            icon={<PlayCircleOutlined />}
            size="large"
            onClick={onStart}
            style={{ flex: 1 }}
          >
            开始
          </Button>
        )}

        {isRunning && (
          <>
            <Button
              icon={<PauseCircleOutlined />}
              size="large"
              onClick={onPause}
              style={{ flex: 1 }}
            >
              暂停
            </Button>
            <Button
              danger
              icon={<StopOutlined />}
              size="large"
              onClick={onStop}
              style={{ flex: 1 }}
            >
              停止
            </Button>
          </>
        )}

        {isPaused && (
          <>
            <Button
              type="primary"
              icon={<PlayCircleOutlined />}
              size="large"
              onClick={onResume}
              style={{ flex: 1 }}
            >
              继续
            </Button>
            <Button
              danger
              icon={<StopOutlined />}
              size="large"
              onClick={onStop}
              style={{ flex: 1 }}
            >
              停止
            </Button>
          </>
        )}

        <Button
          icon={<RedoOutlined />}
          size="large"
          onClick={onRetry}
        >
          重试
        </Button>

        <Button
          icon={<SettingOutlined />}
          size="large"
          onClick={onSettings}
        />

        <Badge count={0} showZero={false}>
          <Button
            icon={<DownloadOutlined />}
            size="large"
            onClick={onDownload}
          />
        </Badge>
      </Space>
    </div>
  )
}

export default MobileActionButtons
