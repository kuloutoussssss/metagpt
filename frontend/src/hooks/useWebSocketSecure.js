/**
 * 安全的 WebSocket Hook
 * 支持通过 Cookie 传递认证 Token，避免 URL 明文传输
 */

import { useRef, useCallback, useState } from 'react'
import { getTokenFromStorage } from '../utils/tokenManager'

/**
 * 获取完整的 WebSocket URL
 * @param {string} projectId - 项目 ID
 * @returns {string} WebSocket URL（不包含 token）
 */
const getWebSocketUrl = (projectId) => {
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const wsHost = window.location.hostname === 'localhost' ? `${window.location.hostname}:${window.location.port}` : `${window.location.hostname}:${window.location.port}`
  return `${wsProtocol}//${wsHost}/api/ws/${projectId}`
}

/**
 * 安全的 WebSocket Hook
 *
 * 安全特性：
 * 1. Token 通过 Cookie 传递，不暴露在 URL 中
 * 2. 支持 HTTPS/WSS 加密传输
 * 3. 自动重连机制
 * 4. 连接状态管理
 *
 * @example
 * const { ws, connect, disconnect, isConnected } = useWebSocketSecure()
 * connect(projectId, onMessage)
 */
export const useWebSocketSecure = () => {
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const [isConnected, setIsConnected] = useState(false)
  const [reconnectAttempts, setReconnectAttempts] = useState(0)
  const [shouldReconnect, setShouldReconnect] = useState(true)

  const maxReconnectAttempts = 5
  const reconnectDelay = 2000 // 初始重连延迟 2 秒

  /**
   * 建立 WebSocket 连接
   */
  const connect = useCallback((projectId, onMessage, onError, onClose) => {
    console.log('[WebSocketSecure] ===== CONNECT CALLED =====')
    console.log('[WebSocketSecure] Project ID:', projectId)
    console.log('[WebSocketSecure] All cookies:', document.cookie)
    console.log('[WebSocketSecure] All localStorage:', JSON.stringify(localStorage))

    // 先关闭之前的连接
    if (wsRef.current && wsRef.current.readyState !== WebSocket.CLOSED) {
      console.log('[WebSocketSecure] Closing previous connection')
      wsRef.current.close()
      wsRef.current = null
    }

    // 清除之前的重连定时器
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
      reconnectTimeoutRef.current = null
    }

    const wsUrl = getWebSocketUrl(projectId)
    const token = getTokenFromStorage()

    console.log('[WebSocketSecure] Connecting to:', wsUrl)
    console.log('[WebSocketSecure] Token from localStorage:', token ? token.substring(0, 20) + '...' : 'null')
    console.log('[WebSocketSecure] Token present:', !!token)

    if (!token) {
      console.error('[WebSocketSecure] No token found in localStorage')
      if (onError) {
        onError({ message: '未登录，请先登录' })
      }
      return
    }

    // 创建 WebSocket 连接
    wsRef.current = new WebSocket(wsUrl)

    wsRef.current.onopen = () => {
      console.log('[WebSocketSecure] Connected')

      // 连接建立后立即发送认证消息
      wsRef.current.send(JSON.stringify({
        type: 'auth',
        token: token
      }))

      setIsConnected(true)
      setReconnectAttempts(0)
    }

    wsRef.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)

        // 过滤不属于当前项目的消息
        if (data.project_id && data.project_id !== projectId) {
          return
        }

        if (onMessage) {
          onMessage(data)
        }
      } catch (error) {
        console.error('[WebSocketSecure] Message parse error:', error)
      }
    }

    wsRef.current.onerror = (error) => {
      console.error('[WebSocketSecure] Error:', error)
      setIsConnected(false)

      if (onError) {
        onError(error)
      }
    }

    wsRef.current.onclose = (event) => {
      console.log('[WebSocketSecure] Disconnected', {
        code: event.code,
        reason: event.reason,
        wasClean: event.wasClean
      })

      setIsConnected(false)

      // 检查是否应该重连
      if (shouldReconnect && !event.wasClean && reconnectAttempts < maxReconnectAttempts) {
        const newAttempts = reconnectAttempts + 1
        setReconnectAttempts(newAttempts)

        // 指数退避
        const delay = reconnectDelay * Math.pow(2, newAttempts - 1)
        console.log(`[WebSocketSecure] Reconnecting in ${delay/1000}s (attempt ${newAttempts}/${maxReconnectAttempts})`)

        reconnectTimeoutRef.current = setTimeout(() => {
          connect(projectId, onMessage, onError, onClose)
        }, delay)
      } else if (reconnectAttempts >= maxReconnectAttempts) {
        console.warn('[WebSocketSecure] Max reconnection attempts reached')

        if (onError) {
          onError({ message: 'Connection failed. Please refresh the page.' })
        }
      }

      if (onClose) {
        onClose(event)
      }
    }

    return wsRef.current
  }, [reconnectAttempts, shouldReconnect, reconnectDelay, maxReconnectAttempts])

  /**
   * 断开 WebSocket 连接
   */
  const disconnect = useCallback(() => {
    console.log('[WebSocketSecure] Disconnecting...')

    // 停止重连
    setShouldReconnect(false)

    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
      reconnectTimeoutRef.current = null
    }

    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }

    setIsConnected(false)
  }, [])

  /**
   * 发送消息
   */
  const send = useCallback((message) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
    } else {
      console.warn('[WebSocketSecure] Cannot send message: not connected')
    }
  }, [])

  return {
    ws: wsRef.current,
    connect,
    disconnect,
    send,
    isConnected,
    reconnectAttempts
  }
}

export default useWebSocketSecure
