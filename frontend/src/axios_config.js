import axios from 'axios'
import { message } from 'antd'

// 配置 axios 拦截器，自动添加 token
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器，处理 401 和 403 错误
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // 清除过期的 token
      localStorage.removeItem('auth_token')
      localStorage.removeItem('username')
      delete axios.defaults.headers.common['Authorization']
      message.error('登录已过期，请重新登录')
      window.location.reload()
    } else if (error.response?.status === 403) {
      // 使用更友好的提示方式
      message.warning('当前功能需要管理员权限')
    }
    return Promise.reject(error)
  }
)

export default axios
