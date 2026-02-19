import React from 'react'
import { Tag } from 'antd'
import { 
  ClockCircleOutlined, 
  SyncOutlined, 
  CheckCircleOutlined, 
  CloseCircleOutlined,
  StopOutlined
} from '@ant-design/icons'
import { getStatusConfig } from '../constants/projectStatus'

/**
 * 状态标签组件
 */
const StatusTag = ({ status, text, size = 'default' }) => {
  const config = getStatusConfig(status)
  
  // 如果提供了自定义文本，使用自定义文本
  const labelText = text || config.label
  
  // 渲染图标
  let icon = null
  if (config.icon && config.icon !== 'null') {
    if (config.icon === 'SyncOutlined') {
      icon = <SyncOutlined spin />
    } else if (config.icon === 'CheckCircleOutlined') {
      icon = <CheckCircleOutlined />
    } else if (config.icon === 'CloseCircleOutlined') {
      icon = <CloseCircleOutlined />
    } else if (config.icon === 'StopOutlined') {
      icon = <StopOutlined />
    } else if (config.icon === 'ClockCircleOutlined') {
      icon = <ClockCircleOutlined />
    }
  }
  
  return (
    <Tag color={config.color} icon={icon} style={{ fontSize: size === 'small' ? '12px' : '14px' }}>
      {labelText}
    </Tag>
  )
}

export default StatusTag
