import { useState, useCallback } from 'react'
import axios from 'axios'
import messageHelper from '../utils/messageHelper'
import { useWebSocketSecure } from './useWebSocketSecure'

export const useProjectManager = (llmConfigured, outputDir, selectedTemplate, useCache) => {
  const [loading, setLoading] = useState(false)
  const [projectId, setProjectId] = useState(null)
  const [projectStatus, setProjectStatus] = useState('idle')
  const [logs, setLogs] = useState([])
  const [artifacts, setArtifacts] = useState({})
  const [selectedArtifact, setSelectedArtifact] = useState(null)
  const [currentArtifactContent, setCurrentArtifactContent] = useState('')
  const [outputPath, setOutputPath] = useState('')
  const [regeneratingFile, setRegeneratingFile] = useState(null)
  const [selectedRetryMode, setSelectedRetryMode] = useState('basic')
  const [agents, setAgents] = useState([])

  const { connect: connectWs, disconnect: disconnectWs, ws } = useWebSocketSecure()

  const addLog = useCallback((log) => {
    console.log('[addLog] 添加日志:', log)
    setLogs(prev => {
      const newLogs = [...prev, { ...log, timestamp: new Date().toLocaleTimeString() }]
      console.log('[addLog] 当前日志数量:', newLogs.length)
      return newLogs
    })
  }, [])

  const fetchProjectArtifacts = async (pid) => {
    try {
      const response = await axios.get(`/api/projects/${pid}`)
      setArtifacts(response.data.artifacts || {})
    } catch (error) {
      console.error('获取项目成果失败:', error)
    }
  }

  const selectArtifact = useCallback((artifactName) => {
    setSelectedArtifact(artifactName)
    setCurrentArtifactContent(artifacts[artifactName])
  }, [artifacts])

  const startProject = async (values, fetchProjects) => {
    try {
      if (!llmConfigured) {
        messageHelper.warning('请先在设置中配置 LLM API')
        return { success: false }
      }

      setLoading(true)
      setLogs([])
      setArtifacts({})
      setSelectedArtifact(null)
      setCurrentArtifactContent('')

      // 创建项目
      const response = await axios.post('/api/projects/', {
        requirement: values.requirement,
        tech_stack: values.techStack,
        project_type: values.projectType,
        output_dir: outputDir,
        template_id: selectedTemplate?.id,
        use_cache: useCache
      })

      // 显示缓存使用情况
      if (response.data.cache_used) {
        addLog({ type: 'info', message: '✓ 使用了缓存的相似需求结果' })
      }
      if (response.data.template_used) {
        addLog({ type: 'info', message: `✓ 使用了模板: ${selectedTemplate.name}` })
      }

      const newProjectId = response.data.project_id
      setProjectId(newProjectId)
      setProjectStatus('processing')
      addLog({ type: 'success', message: `项目 ${newProjectId} 创建成功` })

      // 建立 WebSocket 连接
      const handleWebSocketMessage = (data) => {
        console.log('[WebSocket] 收到消息:', data)
        console.log('[WebSocket] 消息类型:', data.type)
        console.log('[WebSocket] 当前项目ID:', newProjectId, '消息项目ID:', data.project_id)

        // 过滤不属于当前项目的消息
        if (data.project_id && data.project_id !== newProjectId) {
          console.log('[WebSocket] 忽略其他项目的消息')
          return
        }

        if (data.type === 'project_started') {
          setAgents(data.agents)
          addLog({ type: 'info', message: '🚀 项目已启动，AI 团队开始工作...' })
          addLog({ type: 'info', message: `👥 团队成员: ${data.agents.map(a => `${a.name} (${a.role})`).join(', ')}` })
        } else if (data.type === 'agent_update') {
          const taskName = data.current_task || '任务完成'
          const progress = Math.round(data.progress * 100)
          addLog({
            type: 'progress',
            message: `📋 ${data.agent_name} (${data.agent_role}): ${taskName} - 进度: ${progress}%`
          })
          setAgents(prev => prev.map(agent =>
            agent.name === data.agent_name
              ? { ...agent, status: data.status, currentTask: taskName, progress: data.progress }
              : agent
          ))
        } else if (data.type === 'info') {
          addLog({ type: 'info', message: data.message })
        } else if (data.type === 'file_generated') {
          addLog({ type: 'success', message: data.message })
        } else if (data.type === 'generation_failed') {
          addLog({ type: 'error', message: data.message })
        } else if (data.type === 'retry_attempt') {
          addLog({ type: 'warning', message: data.message })
        } else if (data.type === 'retry_failed') {
          addLog({ type: 'error', message: data.message })
        } else if (data.type === 'regenerate_progress') {
          const status = data.status
          if (status === 'started') {
            addLog({ type: 'info', message: data.message })
          } else if (status === 'generating') {
            addLog({ type: 'progress', message: data.message })
          } else if (status === 'completed') {
            addLog({ type: 'success', message: data.message })
            if (data.content) {
              setArtifacts(prev => ({
                ...prev,
                [data.file_name]: data.content
              }))
              if (selectedArtifact === data.file_name) {
                setCurrentArtifactContent(data.content)
              }
            }
          } else if (status === 'error') {
            addLog({ type: 'error', message: data.message })
          }
        } else if (data.type === 'error') {
          const errorMsg = data.message || data.error || '未知错误'
          addLog({ type: 'error', message: `❌ 错误: ${errorMsg}` })
          if (errorMsg.includes('asyncio')) {
            console.warn('[WebSocket] 检测到asyncio错误，已修复')
          }
        } else if (data.type === 'project_completed') {
          setProjectStatus('completed')
          setOutputPath(data.output_path)
          addLog({ type: 'success', message: `🎉 项目完成！所有文档和代码已生成到: ${data.output_path}` })
          addLog({ type: 'info', message: `📦 生成的文件: ${data.artifacts.join(', ')}` })
          fetchProjectArtifacts(newProjectId)
        }
      }

      const handleWebSocketError = (error) => {
        let errorMsg = 'WebSocket 连接错误'
        if (error.message) {
          errorMsg = `WebSocket 错误: ${error.message}`
        } else if (error.code) {
          errorMsg = `WebSocket 错误 (代码 ${error.code}): ${error.reason || '未知原因'}`
        }
        addLog({ type: 'error', message: `❌ ${errorMsg}` })
        console.error('WebSocket error:', error)
      }

      connectWs(newProjectId, handleWebSocketMessage, handleWebSocketError, () => {
        addLog({ type: 'info', message: '连接已关闭' })
      })

      await fetchProjects()
      return { success: true }
    } catch (error) {
      messageHelper.error('创建项目失败: ' + error.message)
      addLog({ type: 'error', message: `创建项目失败: ${error.message}` })
      return { success: false }
    } finally {
      setLoading(false)
    }
  }

  const handleRegenerateWithMode = async (fileName, mode) => {
    if (!projectId) {
      messageHelper.error('请先选择项目')
      return
    }

    setRegeneratingFile(fileName)
    setSelectedRetryMode(mode)

    try {
      const modeNames = {
        'basic': '基础重试',
        'smart': '智能重试',
        'fallback': '备用策略重试'
      }

      message.loading({ content: `正在重新生成文件 (${modeNames[mode]})...`, key: 'regenerate' })
      addLog({ type: 'info', message: `🔄 开始重新生成文件: ${fileName} (使用${modeNames[mode]})` })

      // 建立WebSocket连接以接收实时更新
      const handleRegenerateMessage = (data) => {
        if (data.type === 'regenerate_progress' && data.file_name === fileName) {
          const status = data.status
          if (status === 'started') {
            addLog({ type: 'info', message: data.message })
          } else if (status === 'info') {
            addLog({ type: 'info', message: data.message })
          } else if (status === 'generating') {
            const retryInfo = data.retry_attempt ? ` (第${data.retry_attempt}/${data.retry_max}次)` : ''
            addLog({ type: 'info', message: data.message + retryInfo })
          } else if (status === 'completed') {
            addLog({ type: 'success', message: data.message })
            if (data.content) {
              setArtifacts(prev => ({
                ...prev,
                [fileName]: data.content
              }))
              if (selectedArtifact === fileName) {
                setCurrentArtifactContent(data.content)
              }
            }
          } else if (status === 'error') {
            addLog({ type: 'error', message: data.message })
          }
        }
      }

      const ws = connectWs(projectId, handleRegenerateMessage,
        () => addLog({ type: 'error', message: 'WebSocket 连接错误' }),
        () => console.log('[Regenerate WebSocket] 连接已关闭')
      )

      const response = await axios.post(
        `/api/projects/${projectId}/regenerate/${fileName}`,
        null,
        { params: { retry_mode: mode } }
      )
      messageHelper.success({ content: response.data.message, key: 'regenerate' })
      addLog({ type: 'success', message: `✅ 文件重新生成成功: ${fileName}` })

      setArtifacts(prev => ({
        ...prev,
        [fileName]: response.data.content
      }))

      if (selectedArtifact === fileName) {
        setCurrentArtifactContent(response.data.content)
      }

      ws?.close()
    } catch (error) {
      console.error('重新生成文件失败:', error)
      messageHelper.error({ content: '重新生成文件失败: ' + (error.response?.data?.detail || error.message), key: 'regenerate' })
      addLog({ type: 'error', message: `❌ 文件重新生成失败: ${fileName} - ${error.response?.data?.detail || error.message}` })
    } finally {
      setRegeneratingFile(null)
    }
  }

  const stopProject = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.close()
      messageHelper.success('项目已停止')
      setProjectStatus('stopped')
      addLog({ type: 'info', message: '🛑 项目已停止' })
    } else {
      messageHelper.warning('没有正在运行的 WebSocket 连接')
    }
  }

  const closeWebSocket = () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.close()
    }
  }

  return {
    loading,
    projectId,
    setProjectId,
    projectStatus,
    setProjectStatus,
    logs,
    setLogs,
    artifacts,
    setArtifacts,
    selectedArtifact,
    setSelectedArtifact,
    currentArtifactContent,
    outputPath,
    regeneratingFile,
    selectedRetryMode,
    agents,
    addLog,
    fetchProjectArtifacts,
    selectArtifact,
    startProject,
    handleRegenerateWithMode,
    stopProject,
    closeWebSocket
  }
}
