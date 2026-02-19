import { message } from 'antd'

/**
 * 消息提示工具函数
 */
export const messageHelper = {
  // 成功消息
  success: (content) => {
    message.success(content)
  },

  // 错误消息
  error: (content, error) => {
    const errorMessage = error ? `${content}: ${error.message || error}` : content
    message.error(errorMessage)
  },

  // 警告消息
  warning: (content) => {
    message.warning(content)
  },

  // 信息消息
  info: (content) => {
    message.info(content)
  },

  // 加载中消息
  loading: (content, duration = 0) => {
    return message.loading(content, duration)
  }
}

// 默认导出
export default messageHelper
