import { useState, useCallback, useEffect, useRef } from 'react'
import axios from 'axios'
import { debounce } from '../utils/debounce'

export const useProjects = (options = {}) => {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const {
    autoRefresh = false,
    refreshInterval = 10000, // 默认 10 秒轮询一次（原来是 5 秒）
    enableDebounce = true,
    debounceDelay = 500,
  } = options

  const fetchCountRef = useRef(0)
  const lastFetchTimeRef = useRef(0)

  // 原始的 fetchProjects 函数
  const rawFetchProjects = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)

      // 限制最小请求间隔，避免过于频繁的请求
      const now = Date.now()
      const timeSinceLastFetch = now - lastFetchTimeRef.current
      if (timeSinceLastFetch < 1000) { // 最小间隔 1 秒
        console.log('[useProjects] 请求过于频繁，已跳过')
        return projects
      }

      const response = await axios.get('/api/projects/')
      lastFetchTimeRef.current = now
      fetchCountRef.current++

      setProjects(response.data)
      return response.data
    } catch (error) {
      console.error('获取项目列表失败:', error)
      setError(error.message || '获取项目列表失败')
      setProjects([])
      return []
    } finally {
      setLoading(false)
    }
  }, [])

  // 防抖版本的 fetchProjects
  const debouncedFetchProjects = useCallback(
    debounce(rawFetchProjects, debounceDelay),
    [debounceDelay]
  )

  // 根据 enableDebounce 选择使用哪个版本
  const fetchProjects = enableDebounce ? debouncedFetchProjects : rawFetchProjects

  // 自动轮询
  useEffect(() => {
    if (!autoRefresh) return

    const interval = setInterval(() => {
      console.log(`[useProjects] 自动轮询 (间隔: ${refreshInterval}ms)`)
      rawFetchProjects() // 轮询时不使用防抖
    }, refreshInterval)

    return () => {
      clearInterval(interval)
      console.log('[useProjects] 停止轮询')
    }
  }, [autoRefresh, refreshInterval, rawFetchProjects])

  return {
    projects,
    setProjects,
    fetchProjects,
    loading,
    error,
    fetchCount: fetchCountRef.current,
  }
}
