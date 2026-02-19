/**
 * Token 管理工具
 * 统一管理 Token 的存储、读取、设置和清除
 */

/**
 * 从 Cookie 中获取 access_token
 * @returns {string|null} access_token 或 null
 */
export const getTokenFromCookie = () => {
  try {
    const cookies = document.cookie.split(';').reduce((acc, cookie) => {
      const [key, value] = cookie.trim().split('=')
      if (key && value) {
        acc[key] = decodeURIComponent(value)
      }
      return acc
    }, {})

    return cookies.access_token || null
  } catch (error) {
    console.error('[TokenManager] Failed to read cookie:', error)
    return null
  }
}

/**
 * 从 Cookie 中获取 refresh_token
 * @returns {string|null} refresh_token 或 null
 */
export const getRefreshTokenFromCookie = () => {
  try {
    const cookies = document.cookie.split(';').reduce((acc, cookie) => {
      const [key, value] = cookie.trim().split('=')
      if (key && value) {
        acc[key] = decodeURIComponent(value)
      }
      return acc
    }, {})

    return cookies.refresh_token || null
  } catch (error) {
    console.error('[TokenManager] Failed to read refresh token from cookie:', error)
    return null
  }
}

/**
 * 设置 Token 到 Cookie
 * 注意：由于是 HttpOnly Cookie，实际上需要后端设置
 * 这里仅用于开发环境的临时测试
 *
 * @param {string} token - access_token
 * @param {number} maxAge - 过期时间（秒），默认 3600（1小时）
 */
export const setTokenInCookie = (token, maxAge = 3600) => {
  // 注意：这只是开发环境的临时方案
  // 生产环境必须使用后端设置的 HttpOnly Cookie
  console.warn('[TokenManager] 设置 Cookie 的推荐方式是通过后端 API')

  // 仅在开发环境使用
  if (process.env.NODE_ENV === 'development') {
    const expires = new Date(Date.now() + maxAge * 1000).toUTCString()
    document.cookie = `access_token=${token}; expires=${expires}; path=/; samesite=lax`
    console.log('[TokenManager] Token set in cookie (development mode)')
  }
}

/**
 * 清除 Cookie 中的 Token
 */
export const clearTokenFromCookie = () => {
  document.cookie = 'access_token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/; samesite=lax'
  console.log('[TokenManager] Token cleared from cookie')
}

/**
 * 从 localStorage 获取 Token（备用方案）
 * @returns {string|null} access_token 或 null
 */
export const getTokenFromStorage = () => {
  try {
    return localStorage.getItem('auth_token')
  } catch (error) {
    console.error('[TokenManager] Failed to read localStorage:', error)
    return null
  }
}

/**
 * 设置 Token 到 localStorage（备用方案）
 * @param {string} token - access_token
 */
export const setTokenInStorage = (token) => {
  try {
    localStorage.setItem('auth_token', token)
  } catch (error) {
    console.error('[TokenManager] Failed to set localStorage:', error)
  }
}

/**
 * 清除 localStorage 中的 Token
 */
export const clearTokenFromStorage = () => {
  try {
    localStorage.removeItem('auth_token')
  } catch (error) {
    console.error('[TokenManager] Failed to clear localStorage:', error)
  }
}

/**
 * 获取 Token（优先从 Cookie，其次 localStorage）
 * @returns {string|null} access_token 或 null
 */
export const getToken = () => {
  // 优先从 Cookie 读取（安全）
  const cookieToken = getTokenFromCookie()
  if (cookieToken) {
    return cookieToken
  }

  // 备用：从 localStorage 读取（不安全，但向后兼容）
  return getTokenFromStorage()
}

/**
 * 设置 Token
 * @param {string} token - access_token
 */
export const setToken = (token) => {
  // 存储到 localStorage（备用方案）
  setTokenInStorage(token)
  // Cookie 由后端设置
}

/**
 * 清除所有 Token
 */
export const clearToken = () => {
  clearTokenFromCookie()
  clearTokenFromStorage()
}

/**
 * 检查是否已认证
 * @returns {boolean} 是否有有效 token
 */
export const isAuthenticated = () => {
  return !!getToken()
}

/**
 * 刷新访问令牌
 * @returns {Promise<{access_token: string, refresh_token: string}>}
 */
export const refreshAccessToken = async () => {
  try {
    const response = await fetch('/api/auth/refresh', {
      method: 'POST',
      credentials: 'include', // 包含 cookies
      headers: {
        'Content-Type': 'application/json'
      }
    })

    if (!response.ok) {
      throw new Error('Token refresh failed')
    }

    const data = await response.json()
    return {
      access_token: data.access_token,
      refresh_token: data.refresh_token
    }
  } catch (error) {
    console.error('[TokenManager] Failed to refresh token:', error)
    throw error
  }
}

/**
 * 检查令牌是否需要刷新
 * @param {string} token - JWT token
 * @returns {boolean} 是否需要刷新
 */
export const shouldRefreshToken = (token) => {
  if (!token) return false

  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    const exp = payload.exp * 1000 // 转换为毫秒
    const now = Date.now()
    const timeUntilExpiry = exp - now

    // 如果令牌在 5 分钟内过期，则刷新
    return timeUntilExpiry < 5 * 60 * 1000
  } catch (error) {
    console.error('[TokenManager] Failed to check token expiry:', error)
    return false
  }
}

export default {
  getTokenFromCookie,
  getTokenFromStorage,
  getToken,
  getRefreshTokenFromCookie,
  setToken,
  clearToken,
  isAuthenticated,
  refreshAccessToken,
  shouldRefreshToken
}
