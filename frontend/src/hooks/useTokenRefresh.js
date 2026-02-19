/**
 * Token 自动刷新 Hook
 * 定期检查并刷新访问令牌
 */
import { useEffect, useRef } from 'react'
import { getTokenFromCookie, isAuthenticated, refreshAccessToken } from '../utils/tokenManager'

const REFRESH_INTERVAL = 4 * 60 * 1000 // 4 分钟（在令牌过期前）
const ERROR_RETRY_INTERVAL = 1 * 60 * 1000 // 1 分钟（错误重试间隔）

/**
 * 使用自动令牌刷新
 */
export const useTokenRefresh = () => {
  const intervalRef = useRef(null)
  const errorRef = useRef(false)

  useEffect(() => {
    // 如果未认证，不启动刷新
    if (!isAuthenticated()) {
      return
    }

    const refreshToken = async () => {
      if (!isAuthenticated()) {
        return
      }

      try {
        const newTokens = await refreshAccessToken()
        console.log('[TokenRefresh] Token refreshed successfully')
        errorRef.current = false

        // 重置间隔为正常刷新间隔
        clearInterval(intervalRef.current)
        intervalRef.current = setInterval(refreshToken, REFRESH_INTERVAL)
      } catch (error) {
        console.error('[TokenRefresh] Failed to refresh token:', error)

        if (!errorRef.current) {
          // 第一次失败，跳转到登录页
          console.log('[TokenRefresh] Redirecting to login...')
          window.location.href = '/login'
        }

        errorRef.current = true

        // 设置错误重试间隔
        clearInterval(intervalRef.current)
        intervalRef.current = setInterval(refreshToken, ERROR_RETRY_INTERVAL)
      }
    }

    // 立即检查并启动定时器
    const token = getTokenFromCookie()
    if (token) {
      try {
        const payload = JSON.parse(atob(token.split('.')[1]))
        const exp = payload.exp * 1000
        const now = Date.now()
        const timeUntilExpiry = exp - now

        // 如果令牌在 5 分钟内过期，立即刷新
        if (timeUntilExpiry < 5 * 60 * 1000) {
          refreshToken()
        } else {
          // 否则设置定时器
          const initialDelay = Math.max(0, timeUntilExpiry - REFRESH_INTERVAL)
          console.log(`[TokenRefresh] First refresh in ${Math.floor(initialDelay / 1000)}s`)
          intervalRef.current = setTimeout(() => {
            refreshToken()
            intervalRef.current = setInterval(refreshToken, REFRESH_INTERVAL)
          }, initialDelay)
        }
      } catch (error) {
        console.error('[TokenRefresh] Failed to parse token:', error)
      }
    }

    // 清理定时器
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        clearTimeout(intervalRef.current)
      }
    }
  }, [])
}

export default useTokenRefresh
