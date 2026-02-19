import axios from 'axios'

export const projectService = {
  // 创建项目
  create: async (data) => {
    const response = await axios.post('/api/projects/', data)
    return response.data
  },

  // 获取项目列表
  list: async (params = {}) => {
    const response = await axios.get('/api/projects/', { params })
    return response.data
  },

  // 获取项目详情
  get: async (projectId) => {
    const response = await axios.get(`/api/projects/${projectId}`)
    return response.data
  },

  // 删除项目
  delete: async (projectId) => {
    const response = await axios.delete(`/api/projects/${projectId}`)
    return response.data
  },

  // 批量删除项目
  deleteBatch: async (projectIds) => {
    const response = await axios.delete('/api/projects/', { data: { project_ids: projectIds } })
    return response.data
  },

  // 重新生成文件
  regenerateFile: async (projectId, fileName, retryMode) => {
    const response = await axios.post(
      `/api/projects/${projectId}/regenerate/${fileName}`,
      null,
      { params: { retry_mode: retryMode } }
    )
    return response.data
  },

  // 获取项目工件
  getArtifacts: async (projectId) => {
    const response = await axios.get(`/api/projects/${projectId}`)
    return response.data.artifacts || {}
  },

  // 获取项目记忆
  getMemories: async (projectId, params = {}) => {
    const response = await axios.get(`/api/projects/${projectId}/memories`, { params })
    return response.data
  },

  // 获取项目对话
  getConversations: async (projectId, params = {}) => {
    const response = await axios.get(`/api/projects/${projectId}/conversations`, { params })
    return response.data
  },

  // 创建检查点
  createCheckpoint: async (projectId, data) => {
    const response = await axios.post(`/api/projects/${projectId}/checkpoints/${data.checkpoint_name}`, {
      completed_agents: data.completed_agents,
      current_agent_index: data.current_agent_index,
      project_status: data.project_status,
      snapshot_data: data.snapshot_data
    })
    return response.data
  },

  // 获取检查点列表
  getCheckpoints: async (projectId) => {
    const response = await axios.get(`/api/projects/${projectId}/checkpoints`)
    return response.data
  },

  // 删除检查点
  deleteCheckpoint: async (projectId, checkpointId) => {
    const response = await axios.delete(`/api/projects/${projectId}/checkpoints/${checkpointId}`)
    return response.data
  },

  // 恢复项目
  resume: async (projectId, data) => {
    const response = await axios.post(`/api/projects/${projectId}/resume`, data)
    return response.data
  }
}
