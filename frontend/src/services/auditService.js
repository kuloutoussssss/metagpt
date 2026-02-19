import axios from 'axios'

export const auditService = {
  // 获取审计日志
  getLogs: async (params = {}) => {
    const response = await axios.get('/api/audit/logs', { params })
    return response.data.logs || []
  },

  // 获取审计统计
  getStatistics: async (params = {}) => {
    const response = await axios.get('/api/audit/statistics', { params })
    return response.data
  }
}
