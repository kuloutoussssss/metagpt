import axios from 'axios'

export const cacheService = {
  // 获取缓存统计
  getStatistics: async () => {
    const response = await axios.get('/api/cache/statistics')
    return response.data
  },

  // 获取缓存列表
  getList: async () => {
    const response = await axios.get('/api/cache/list')
    return response.data
  },

  // 删除单个缓存项
  deleteItem: async (cacheKey) => {
    const response = await axios.delete(`/api/cache/${cacheKey}`)
    return response.data
  },

  // 清空缓存
  clear: async () => {
    const response = await axios.delete('/api/cache')
    return response.data
  }
}
