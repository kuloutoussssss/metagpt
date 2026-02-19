import { useRef, useCallback, useState } from 'react'

export const useProjectWebSocket = () => {
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const maxReconnectAttempts = 5
  const reconnectDelay = 2000 // 初始重连延迟 2 秒
  const [reconnectAttempts, setReconnectAttempts] = useState(0)
  const [shouldReconnect, setShouldReconnect] = useState(true)

  const connectWebSocket = useCallback((projectId, onMessage, onError, onClose) => {
    // 先关闭之前的连接
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }

    // 清除之前的重连定时器
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
      reconnectTimeoutRef.current = null
    }

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsHost = window.location.hostname === 'localhost' ? 'localhost:8000' : `${window.location.hostname}:8000`
    const wsUrl = `${wsProtocol}//${wsHost}/api/ws/${projectId}`

    console.log('[DEBUG] WebSocket URL:', wsUrl)
    wsRef.current = new WebSocket(wsUrl)

    wsRef.current.onopen = () => {
      console.log('[DEBUG] WebSocket onopen triggered')
      setReconnectAttempts(0) // 连接成功，重置重连次数
    }

    wsRef.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch (error) {
        console.error('[WebSocket] 解析消息失败:', error)
      }
    }

    wsRef.current.onerror = (error) => {
      console.log('[DEBUG] WebSocket onerror triggered', error)
      console.error('[WebSocket] 错误详情:', error)
      onError(error)
    }

    wsRef.current.onclose = (event) => {
      console.log('[DEBUG] WebSocket onclose triggered', event)

      // 检查是否应该重连（非正常关闭且允许重连）
      if (shouldReconnect && !event.wasClean && reconnectAttempts < maxReconnectAttempts) {
        const newAttempts = reconnectAttempts + 1
        setReconnectAttempts(newAttempts)

        // 指数退避：延迟时间随重连次数增加
        const delay = reconnectDelay * Math.pow(2, newAttempts - 1)
        console.log(`[WebSocket] ${delay/1000} 秒后尝试第 ${newAttempts} 次重连...`)

        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('[WebSocket] 正在重连...')
          connectWebSocket(projectId, onMessage, onError, onClose)
        }, delay)
      } else if (reconnectAttempts >= maxReconnectAttempts) {
        console.warn('[WebSocket] 已达到最大重连次数，停止重连')
        onError({ message: 'WebSocket 连接失败，请刷新页面重试' })
      }

      onClose()
    }

    return wsRef.current
  }, [reconnectAttempts, shouldReconnect, reconnectDelay, maxReconnectAttempts])

  const closeWebSocket = useCallback(() => {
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
  }, [])

  return {
    wsRef,
    connectWebSocket,
    closeWebSocket,
    reconnectAttempts
  }
}
