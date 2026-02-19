// 项目状态常量
export const PROJECT_STATUS = {
  IDLE: 'idle',
  PENDING: 'pending',
  WORKING: 'working',
  PROCESSING: 'processing',
  COMPLETED: 'completed',
  ERROR: 'error',
  STOPPED: 'stopped'
}

// 项目状态配置
export const STATUS_CONFIG = {
  [PROJECT_STATUS.IDLE]: { color: 'default', icon: null, label: '空闲' },
  [PROJECT_STATUS.PENDING]: { color: 'default', icon: null, label: '待处理' },
  [PROJECT_STATUS.WORKING]: { color: 'processing', icon: 'SyncOutlined', label: '进行中' },
  [PROJECT_STATUS.PROCESSING]: { color: 'processing', icon: 'SyncOutlined', label: '处理中' },
  [PROJECT_STATUS.COMPLETED]: { color: 'success', icon: 'CheckCircleOutlined', label: '已完成' },
  [PROJECT_STATUS.ERROR]: { color: 'error', icon: 'CloseCircleOutlined', label: '错误' },
  [PROJECT_STATUS.STOPPED]: { color: 'warning', icon: 'StopOutlined', label: '已停止' }
}

// 获取状态配置
export const getStatusConfig = (status) => STATUS_CONFIG[status] || STATUS_CONFIG[PROJECT_STATUS.IDLE]

// 判断项目是否进行中
export const isProjectRunning = (status) => 
  status === PROJECT_STATUS.WORKING || 
  status === PROJECT_STATUS.PROCESSING

// 判断项目是否已完成
export const isProjectCompleted = (status) => status === PROJECT_STATUS.COMPLETED
