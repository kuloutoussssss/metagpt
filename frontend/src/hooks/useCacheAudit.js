import { useState, useCallback } from 'react'
import axios from 'axios'
import messageHelper from '../utils/messageHelper'

export const useCacheAudit = () => {
  const [cacheStats, setCacheStats] = useState(null)
  const [auditLogs, setAuditLogs] = useState([])
  const [auditStats, setAuditStats] = useState(null)

  const fetchCacheStats = useCallback(async () => {
    try {
      const response = await axios.get('/api/cache/statistics')
      setCacheStats(response.data)
    } catch (error) {
      console.error('获取缓存统计失败:', error)
      messageHelper.error('获取缓存统计失败', error)
    }
  }, [])

  const handleClearCache = useCallback(async () => {
    try {
      await axios.delete('/api/cache')
      messageHelper.success('缓存已清空')
      await fetchCacheStats()
    } catch (error) {
      console.error('清空缓存失败:', error)
      messageHelper.error('清空缓存失败', error)
    }
  }, [fetchCacheStats])

  const fetchAuditLogs = useCallback(async (limit = 50) => {
    try {
      const response = await axios.get('/api/audit/logs', { params: { limit } })
      setAuditLogs(response.data.logs || [])
    } catch (error) {
      console.error('获取审计日志失败:', error)
      messageHelper.error('获取审计日志失败', error)
    }
  }, [])

  const fetchAuditStats = useCallback(async (days = 30) => {
    try {
      const response = await axios.get('/api/audit/statistics', { params: { days } })
      setAuditStats(response.data)
    } catch (error) {
      console.error('获取审计统计失败:', error)
      messageHelper.error('获取审计统计失败', error)
    }
  }, [])

  const refreshAudit = useCallback(async () => {
    await fetchCacheStats()
    await fetchAuditLogs()
    await fetchAuditStats()
  }, [fetchCacheStats, fetchAuditLogs, fetchAuditStats])

  return {
    cacheStats,
    setCacheStats,
    auditLogs,
    setAuditLogs,
    auditStats,
    setAuditStats,
    fetchCacheStats,
    handleClearCache,
    fetchAuditLogs,
    fetchAuditStats,
    refreshAudit
  }
}
