import axios from 'axios'

export const configService = {
  // 获取配置
  getConfig: async () => {
    const response = await axios.get('/api/config')
    return response.data
  },

  // 更新配置
  updateConfig: async (data) => {
    const response = await axios.post('/api/config', data)
    return response.data
  },

  // 测试 LLM 连接
  testLlm: async (data) => {
    const response = await axios.post('/api/llm/test', data)
    return response.data
  },

  // 保存 LLM 配置
  saveLlmConfig: async (data) => {
    const response = await axios.post('/api/llm/config', data)
    return response.data
  },

  // 获取 LLM 提供商列表
  getLlmProviders: async () => {
    const response = await axios.get('/api/llm/providers')
    return response.data.providers || []
  }
}
