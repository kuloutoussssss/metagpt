/**
 * API 客户端
 * 提供统一的 API 请求方法，支持自动刷新令牌
 */
import { getTokenFromCookie, refreshAccessToken, shouldRefreshToken } from './tokenManager'

// 刷新令牌的锁，防止并发请求重复刷新
let isRefreshing = false
let refreshSubscribers = []

/**
 * 将等待的请求加入队列
 * @param {Function} callback - 令牌刷新成功后执行的回调
 */
const subscribeTokenRefresh = (callback) => {
  refreshSubscribers.push(callback)
}

/**
 * 通知所有等待的请求令牌已刷新
 * @param {string} newToken - 新的访问令牌
 */
const onTokenRefreshed = (newToken) => {
  refreshSubscribers.forEach(callback => callback(newToken))
  refreshSubscribers = []
}

/**
 * 创建通用的 fetch 请求方法
 * @param {string} url - 请求 URL
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
const apiFetch = async (url, options = {}) => {
  // 合并默认选项
  const defaultOptions = {
    credentials: 'include', // 包含 cookies
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    }
  }

  // 获取当前的访问令牌
  const token = getTokenFromCookie()

  // 检查是否需要刷新令牌
  if (token && shouldRefreshToken(token) && !url.includes('/api/auth/refresh')) {
    if (!isRefreshing) {
      isRefreshing = true
      try {
        const newTokens = await refreshAccessToken()
        isRefreshing = false
        onTokenRefreshed(newTokens.access_token)
      } catch (error) {
        isRefreshing = false
        // 刷新失败，清除本地状态
        window.location.href = '/login'
        throw error
      }
    } else {
      // 等待令牌刷新完成
      await new Promise(resolve => {
        subscribeTokenRefresh(resolve)
      })
    }
  }

  // 添加授权头
  if (token && !options.headers?.Authorization) {
    defaultOptions.headers.Authorization = `Bearer ${token}`
  }

  try {
    const response = await fetch(url, { ...options, ...defaultOptions })

    // 处理 401 未授权响应
    if (response.status === 401 && !url.includes('/api/auth/login')) {
      // 尝试刷新令牌
      if (!isRefreshing) {
        isRefreshing = true
        try {
          const newTokens = await refreshAccessToken()
          isRefreshing = false
          onTokenRefreshed(newTokens.access_token)

          // 重试原始请求
          defaultOptions.headers.Authorization = `Bearer ${newTokens.access_token}`
          return fetch(url, { ...options, ...defaultOptions })
        } catch (error) {
          isRefreshing = false
          // 刷新失败，跳转到登录页
          window.location.href = '/login'
          throw error
        }
      } else {
        // 等待令牌刷新完成
        await new Promise(resolve => {
          subscribeTokenRefresh(resolve)
        })
        return fetch(url, { ...options, ...defaultOptions })
      }
    }

    return response
  } catch (error) {
    console.error('[APIClient] Request failed:', error)
    throw error
  }
}

/**
 * GET 请求
 * @param {string} url - 请求 URL
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
export const get = (url, options = {}) => {
  return apiFetch(url, { ...options, method: 'GET' })
}

/**
 * POST 请求
 * @param {string} url - 请求 URL
 * @param {object} data - 请求体数据
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
export const post = (url, data = {}, options = {}) => {
  return apiFetch(url, {
    ...options,
    method: 'POST',
    body: JSON.stringify(data)
  })
}

/**
 * PUT 请求
 * @param {string} url - 请求 URL
 * @param {object} data - 请求体数据
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
export const put = (url, data = {}, options = {}) => {
  return apiFetch(url, {
    ...options,
    method: 'PUT',
    body: JSON.stringify(data)
  })
}

/**
 * DELETE 请求
 * @param {string} url - 请求 URL
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
export const del = (url, options = {}) => {
  return apiFetch(url, { ...options, method: 'DELETE' })
}

/**
 * PATCH 请求
 * @param {string} url - 请求 URL
 * @param {object} data - 请求体数据
 * @param {object} options - fetch 选项
 * @returns {Promise<Response>}
 */
export const patch = (url, data = {}, options = {}) => {
  return apiFetch(url, {
    ...options,
    method: 'PATCH',
    body: JSON.stringify(data)
  })
}

export default {
  get,
  post,
  put,
  delete: del,
  patch,
  fetch: apiFetch
}
