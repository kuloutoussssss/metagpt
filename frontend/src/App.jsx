import { useState, useEffect, useRef, useMemo } from 'react'
import { Layout, Button, Tag, Tabs, Space, Modal, Drawer, Typography, Form, Dropdown, Card, Input } from 'antd'
import messageHelper from './utils/messageHelper'
import { RocketOutlined, UserOutlined, LogoutOutlined, SettingOutlined, SearchOutlined, ExperimentOutlined, AppstoreOutlined, UnorderedListOutlined, TeamOutlined, ApiOutlined, ThunderboltOutlined, SafetyOutlined } from '@ant-design/icons'
import { useI18n } from './contexts/I18nContext'
import { useConfig } from './hooks/useConfig'
import { useLLMConfig } from './hooks/useLLMConfig'
import { useProjects } from './hooks/useProjects'
import { useTemplate } from './hooks/useTemplate'
import { useCacheAudit } from './hooks/useCacheAudit'
import { useWebSocketSecure } from './hooks/useWebSocketSecure'
import { useTokenRefresh } from './hooks/useTokenRefresh'
import TaskList from './TaskList'
import TemplateSelector from './components/TemplateSelector'
import LoginPage from './components/LoginPage'
import UserManagement from './components/UserManagement'
import UserProfile from './components/UserProfile'
import TemplateCreator from './components/TemplateCreator'
import MemoryManager from './components/MemoryManager'
import KnowledgeManager from './components/KnowledgeManager'
import RecommendationPanel from './components/RecommendationPanel'
import CollaborationManager from './components/CollaborationManager'
import AdvancedSearch from './components/AdvancedSearch'
import PerformanceMonitor from './components/PerformanceMonitor'
import LLMConfig from './components/LLMConfig'
import MobileLayout from './components/MobileLayout'
import MobileProjectList from './components/MobileProjectList'
import MobileAgentPanel from './components/MobileAgentPanel'
import MobileActionButtons from './components/MobileActionButtons'
import LanguageSwitcher from './components/LanguageSwitcher'
import ProjectResume from './components/ProjectResume'
import LogConsole from './components/LogConsole'
import AgentPanel from './components/AgentPanel'
import ProjectDevelopment from './pages/ProjectDevelopment'
import SystemManagement from './pages/SystemManagement'
import SecuritySettings from './components/SecuritySettings'
import './axios_config'
import './App.css'
import axios from 'axios'

const { Header, Content, Footer } = Layout

function App() {
  const { t } = useI18n()
  const [form] = Form.useForm()

  // 自动刷新令牌
  useTokenRefresh()

  // 获取 cacheStats 用于 handleNewFeaturesTabChange
  const { cacheStats, refreshAudit, fetchCacheStats, auditStats } = useCacheAudit()

  // 基础状态
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [username, setUsername] = useState(null)
  const [mobileActiveKey, setMobileActiveKey] = useState('home')
  const [isMobile, setIsMobile] = useState(false)
  const [useCache, setUseCache] = useState(true)
  const [newFeaturesTabActiveKey, setNewFeaturesTabActiveKey] = useState('templates')
  const [activeTab, setActiveTab] = useState('project')

  // 模态框可见性状态
  const [memoryManagerVisible, setMemoryManagerVisible] = useState(false)
  const [knowledgeManagerVisible, setKnowledgeManagerVisible] = useState(false)
  const [recommendationVisible, setRecommendationVisible] = useState(false)
  const [collaborationVisible, setCollaborationVisible] = useState(false)
  const [searchVisible, setSearchVisible] = useState(false)
  const [performanceVisible, setPerformanceVisible] = useState(false)
  const [projectResumeVisible, setProjectResumeVisible] = useState(false)
  const [securityVisible, setSecurityVisible] = useState(false)

  // 使用自定义 hooks
  const { outputDir, setOutputDir, configVisible, setConfigVisible, fetchConfig, saveConfig } = useConfig()
  const { llmConfig, setLlmConfig, llmConfigured, llmProviders, selectedProvider, testLoading, testResult, setTestResult, fetchLlmProviders, handleLlmConfigSave, handleTestLlm, handleProviderChange } = useLLMConfig()
  const { projects, fetchProjects } = useProjects()
  const { templateModalVisible, setTemplateModalVisible, templateCreatorVisible, setTemplateCreatorVisible, selectedTemplate, setSelectedTemplate, handleSelectTemplate } = useTemplate(form)

  // 安全的 WebSocket Hook
  const { connect: connectWs, disconnect: disconnectWs, isConnected: wsIsConnected } = useWebSocketSecure()

  // 项目管理相关状态
  const [loading, setLoading] = useState(false)
  const [projectId, setProjectId] = useState(null)
  const [agents, setAgents] = useState([])
  const [projectStatus, setProjectStatus] = useState('idle')
  const [logs, setLogs] = useState([])
  const [artifacts, setArtifacts] = useState({})
  const [selectedArtifact, setSelectedArtifact] = useState(null)
  const [currentArtifactContent, setCurrentArtifactContent] = useState('')
  const [outputPath, setOutputPath] = useState('')


  const wsRef = useRef(null)
  const logsRef = useRef(null)

  // 日志添加函数
  const addLog = (log) => {
    console.log('[addLog] 添加日志:', log)
    setLogs(prev => {
      const newLogs = [...prev, { ...log, timestamp: new Date().toLocaleTimeString() }]
      console.log('[addLog] 当前日志数量:', newLogs.length)
      return newLogs
    })
  }

  // 移动端检测
  useEffect(() => {
    const checkMobile = () => setIsMobile(window.innerWidth <= 768)
    checkMobile()
    window.addEventListener('resize', checkMobile)
    return () => window.removeEventListener('resize', checkMobile)
  }, [])

  // 初始化数据
  useEffect(() => {
    if (isLoggedIn) {
      fetchProjects()
      fetchConfig()
      fetchLlmProviders()
    }
    return () => {
      if (wsRef.current) wsRef.current.close()
    }
  }, [isLoggedIn])

  // 监听认证过期事件
  useEffect(() => {
    const handleAuthExpired = () => {
      setIsLoggedIn(false)
      setUsername(null)
    }
    window.addEventListener('auth-expired', handleAuthExpired)
    return () => window.removeEventListener('auth-expired', handleAuthExpired)
  }, [])

  // 日志自动滚动（带节流）
  const scrollDebounced = useMemo(() => {
    let timeoutId = null
    return () => {
      if (timeoutId) clearTimeout(timeoutId)
      timeoutId = setTimeout(() => {
        if (logsRef.current) {
          logsRef.current.scrollTop = logsRef.current.scrollHeight
        }
      }, 100)
    }
  }, [])

  useEffect(() => {
    scrollDebounced()
  }, [logs, scrollDebounced])

  // 监听从任务列表切换到项目开发页面的事件
  useEffect(() => {
    const handleSwitchToProject = async (event) => {
      const { projectId } = event.detail
      setActiveTab('project')

      // 使用统一的项目初始化函数
      await initializeProject(projectId, { loadHistory: true, connectWebSocket: true })
    }

    window.addEventListener('switch-to-project', handleSwitchToProject)
    return () => {
      window.removeEventListener('switch-to-project', handleSwitchToProject)
    }
  }, [])

  const handleLogin = (username, _token) => {
    setIsLoggedIn(true)
    setUsername(username)
    fetchProjects()
    fetchConfig()
    fetchLlmProviders()
  }

  const handleLogout = () => {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('username')
    setIsLoggedIn(false)
    setUsername(null)
    delete axios.defaults.headers.common['Authorization']
    messageHelper.success('已退出登录')
  }

  const startProject = async (values) => {
    try {
      if (!llmConfigured) {
        messageHelper.warning('请先在设置中配置 LLM API')
        setConfigVisible(true)
        return
      }

      setLoading(true)

      const response = await axios.post('/api/projects/', {
        requirement: values.requirement,
        tech_stack: values.techStack,
        project_type: values.projectType,
        output_dir: outputDir,
        template_id: selectedTemplate?.id,
        use_cache: useCache
      })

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

      // 调用 resume API 启动项目执行
      await axios.post(`/api/projects/${newProjectId}/resume`, null, {
        params: {
          from_checkpoint: false
        }
      })
      addLog({ type: 'success', message: `项目 ${newProjectId} 启动成功，AI 团队正在执行...` })

      // 使用统一的项目初始化函数（重置 artifacts，不加载历史数据）
      await initializeProject(newProjectId, {
        loadHistory: false,
        connectWebSocket: true,
        resetArtifacts: true
      })

      setLoading(false)
    } catch (error) {
      messageHelper.error('创建项目失败', error)
      setLoading(false)
    }
  }

  const fetchProjectArtifacts = async (pid) => {
    try {
      const response = await axios.get(`/api/projects/${pid}`)
      setArtifacts(response.data.artifacts || {})
    } catch (error) {
      console.error('获取项目成果失败:', error)
    }
  }

  // ==================== 复用的 WebSocket 消息处理器 ====================
  const createWebSocketHandler = (pid) => {
    return (data) => {
      if (data.project_id && data.project_id !== pid) return

      if (data.type === 'project_started') {
        if (agents.length === 0) {
          setAgents(data.agents)
          addLog({ type: 'info', message: '🚀 项目已启动，AI 团队开始工作...' })
          addLog({ type: 'info', message: `👥 团队成员: ${data.agents.map(a => `${a.name} (${a.role})`).join(', ')}` })
        }
      } else if (data.type === 'agent_update') {
        const taskName = data.current_task || '任务完成'
        const progress = Math.round(data.progress * 100)
        addLog({ type: 'progress', message: `📋 ${data.agent_name} (${data.agent_role}): ${taskName} - 进度: ${progress}%` })
        setAgents(prev => prev.map(agent =>
          agent.name === data.agent_name
            ? { ...agent, status: data.status, currentTask: taskName, progress: data.progress }
            : agent
        ))
        // Agent 状态更新时触发任务列表刷新
        window.dispatchEvent(new Event('task-refresh'))
      } else if (data.type === 'info') {
        addLog({ type: 'info', message: data.message })
      } else if (data.type === 'file_generated') {
        addLog({ type: 'success', message: data.message })
      } else if (data.type === 'generation_failed') {
        addLog({ type: 'error', message: data.message })
      } else if (data.type === 'error') {
        const errorMsg = data.message || data.error || '未知错误'
        addLog({ type: 'error', message: `❌ 错误: ${errorMsg}` })
      } else if (data.type === 'project_completed') {
        setProjectStatus('completed')
        setOutputPath(data.output_path)
        addLog({ type: 'success', message: `🎉 项目完成！所有文档和代码已生成到: ${data.output_path}` })
        addLog({ type: 'info', message: `📦 生成的文件: ${data.artifacts.join(', ')}` })
        fetchProjectArtifacts(pid)
      }
    }
  }

  // ==================== 加载项目历史数据 ====================
  const loadProjectHistory = async (pid) => {
    try {
      addLog({ type: 'info', message: `📂 正在加载项目详情: ${pid}` })

      // 获取项目详细信息
      const response = await axios.get(`/api/projects/${pid}`)
      const projectData = response.data

      // 填充表单
      form.setFieldsValue({
        requirement: projectData.requirement,
        techStack: projectData.tech_stack,
        projectType: projectData.project_type
      })

      addLog({ type: 'info', message: `📋 项目信息: ${projectData.project_type} - ${projectData.tech_stack}` })
      addLog({ type: 'info', message: `📝 需求: ${projectData.requirement.substring(0, 100)}${projectData.requirement.length > 100 ? '...' : ''}` })

      // 加载项目成果
      if (projectData.artifacts) {
        setArtifacts(projectData.artifacts)
        const firstArtifact = Object.keys(projectData.artifacts)[0]
        if (firstArtifact) {
          setSelectedArtifact(firstArtifact)
          setCurrentArtifactContent(projectData.artifacts[firstArtifact])
        }
        const artifactList = Object.keys(projectData.artifacts).join(', ')
        addLog({ type: 'success', message: `📦 项目成果: ${artifactList}` })
      }
      if (projectData.output_path) {
        setOutputPath(projectData.output_path)
        addLog({ type: 'info', message: `📁 保存路径: ${projectData.output_path}` })
      }

      // 获取项目的任务（即 agents）
      const tasksResponse = await axios.get(`/api/projects/${pid}/tasks`)
      const tasks = tasksResponse.data || []

      if (tasks.length > 0) {
        const agentsData = tasks.map(task => ({
          name: task.agent_name,
          role: task.agent_role,
          status: task.status === 'working' ? 'working' : task.status === 'completed' ? 'completed' : 'idle',
          currentTask: task.current_task || '等待中',
          progress: task.progress || 0
        }))

        // 去重：按 name + role 组合去重，保留最新的状态
        const uniqueAgents = agentsData.reduce((acc, agent) => {
          const key = `${agent.name}-${agent.role}`
          const existing = acc.find(a => `${a.name}-${a.role}` === key)
          if (existing) {
            Object.assign(existing, agent)
          } else {
            acc.push(agent)
          }
          return acc
        }, [])

        setAgents(uniqueAgents)
        addLog({ type: 'info', message: `👥 团队成员: ${uniqueAgents.map(a => `${a.name} (${a.role})`).join(', ')}` })
      }

      // 获取项目历史日志
      const logsResponse = await axios.get(`/api/projects/${pid}/logs?limit=200`)
      const historyLogs = logsResponse.data || []

      if (historyLogs.length > 0) {
        addLog({ type: 'info', message: '--- 项目历史日志 ---' })
        let validLogCount = 0
        historyLogs.forEach(log => {
          // 过滤掉无效的简单 agent 名称（如 "王伟"、"李华" 等）
          const message = log.message?.trim()
          const isSimpleName = /^[\u4e00-\u9fa5]{2,4}$/.test(message)
          if (!isSimpleName) {
            addLog({
              type: log.level || 'info',
              message: log.message
            })
            validLogCount++
          }
        })
        addLog({ type: 'info', message: `--- 共加载 ${validLogCount} 条历史日志 ---` })
      } else {
        addLog({ type: 'warning', message: '⚠️ 暂无历史日志' })
      }

      addLog({ type: 'success', message: `✅ 项目 ${pid} 详情加载完成` })

      return projectData.status
    } catch (error) {
      console.error('加载项目历史失败:', error)
      addLog({ type: 'error', message: `❌ 加载项目详情失败: ${error.message}` })
      throw error
    }
  }

  // ==================== 建立项目 WebSocket 连接 ====================
  const connectProjectWebSocket = (pid) => {
    addLog({ type: 'info', message: `🔌 正在建立实时连接...` })
    connectWs(pid, createWebSocketHandler(pid), (error) => {
      addLog({ type: 'error', message: `❌ WebSocket 连接错误` })
    }, () => {
      addLog({ type: 'info', message: '连接已关闭' })
      // WebSocket 关闭时触发任务列表刷新
      window.dispatchEvent(new Event('task-refresh'))
    })
  }

  // ==================== 初始化项目（根据状态决定是否连接 WebSocket）====================
  const initializeProject = async (pid, options = {}) => {
    const { loadHistory = true, connectWebSocket = true, resetArtifacts = false } = options

    // 重置状态
    if (loadHistory) {
      setLogs([])
    }
    if (resetArtifacts) {
      setArtifacts({})
      setSelectedArtifact(null)
      setCurrentArtifactContent('')
    }
    setProjectId(pid)

    // 加载历史数据
    let projectStatus = 'unknown'
    if (loadHistory) {
      projectStatus = await loadProjectHistory(pid)
    }

    // 根据项目状态决定是否建立 WebSocket 连接
    if (connectWebSocket && projectStatus === 'processing') {
      setProjectStatus('processing')
      connectProjectWebSocket(pid)
    } else {
      setProjectStatus(projectStatus)
    }

    // 刷新项目列表
    await fetchProjects()
  }

  const handleResumeProject = async (pid, fromCheckpoint = true, checkpointName = null) => {
    try {
      if (!llmConfigured) {
        messageHelper.warning('请先在设置中配置 LLM API')
        setConfigVisible(true)
        return
      }

      setLoading(true)

      addLog({ type: 'info', message: `开始恢复项目 ${pid}...` })

      // 获取项目详细信息并填充表单
      try {
        const projectResponse = await axios.get(`/api/projects/${pid}`)
        const projectData = projectResponse.data

        // 填充表单
        form.setFieldsValue({
          requirement: projectData.requirement,
          techStack: projectData.tech_stack,
          projectType: projectData.project_type
        })

        addLog({ type: 'info', message: `项目信息已加载: ${projectData.project_type} - ${projectData.tech_stack}` })
      } catch (error) {
        console.error('获取项目信息失败:', error)
        addLog({ type: 'warning', message: '⚠️ 无法加载项目详细信息' })
      }

      // 调用恢复API
      const response = await axios.post(`/api/projects/${pid}/resume`, null, {
        params: {
          from_checkpoint: fromCheckpoint,
          checkpoint_name: checkpointName
        }
      })

      addLog({ type: 'success', message: `项目 ${pid} 恢复成功` })

      // 使用统一的项目初始化函数（重置 artifacts，不加载历史数据）
      await initializeProject(pid, {
        loadHistory: false,
        connectWebSocket: true,
        resetArtifacts: true
      })

      setLoading(false)
    } catch (error) {
      messageHelper.error('恢复项目失败', error)
      addLog({ type: 'error', message: `恢复项目失败: ${error.message}` })
      setLoading(false)
    }
  }

  const selectArtifact = (artifactName) => {
    setSelectedArtifact(artifactName)
    setCurrentArtifactContent(artifacts[artifactName])
  }

  const handleNewFeaturesTabChange = (key) => {
    setNewFeaturesTabActiveKey(key)
    if (key === 'cache' && !cacheStats) {
      fetchCacheStats()
    } else if (key === 'audit' && !auditStats) {
      refreshAudit()
    }
  }

  const handleMobileMenuSelect = (key) => {
    setMobileActiveKey(key)
    switch (key) {
      case 'knowledge': setKnowledgeManagerVisible(true); break
      case 'collaboration': setCollaborationVisible(true); break
      case 'search': setSearchVisible(true); break
      case 'performance': setPerformanceVisible(true); break
      case 'security': setSecurityVisible(true); break
      default: break
    }
  }

  // 未登录显示登录页
  if (!isLoggedIn) {
    return <LoginPage onLogin={handleLogin} />
  }

  // 移动端布局
  if (isMobile) {
    return (
      <MobileLayout activeKey={mobileActiveKey} onMenuSelect={handleMobileMenuSelect}>
        <MobileProjectList projects={projects} onProjectClick={(project) => setProjectId(project.project_id)} />
        {projectId && (
          <MobileAgentPanel 
            agents={agents}
            onAction={(action) => {
              if (action === 'knowledge') setKnowledgeManagerVisible(true)
              if (action === 'recommendation') setRecommendationVisible(true)
              if (action === 'collaboration') setCollaborationVisible(true)
            }}
          />
        )}
        <MobileActionButtons
          status={projectStatus}
          onStart={() => form.submit()}
          onPause={() => messageHelper.info('暂停功能开发中...')}
          onResume={() => messageHelper.info('恢复功能开发中...')}
          onStop={() => {
            if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
              wsRef.current.close()
              setProjectStatus('stopped')
              addLog({ type: 'info', message: '🛑 项目已停止' })
            }
          }}
          onRetry={() => messageHelper.info('重试功能开发中...')}
          onSettings={() => setConfigVisible(true)}
          onDownload={() => messageHelper.info('下载功能开发中...')}
        />
      </MobileLayout>
    )
  }

  return (
    <Layout>
      <Header className="header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <RocketOutlined style={{ fontSize: '32px', color: 'white' }} />
          <Typography.Title level={3} style={{ margin: 0, color: 'white' }}>{t('header.title')}</Typography.Title>
        </div>
        <div className="header-actions">
          <Space>
            {llmConfigured ? (
              <Tag icon={<ThunderboltOutlined />} color="success">{t('header.aiReady')}</Tag>
            ) : (
              <Tag icon={<ApiOutlined />} color="warning">{t('header.aiNotConfigured')}</Tag>
            )}
            <Dropdown menu={{ items: [{ key: 'logout', icon: <LogoutOutlined />, label: t('header.logout'), onClick: handleLogout }] }}>
              <Button icon={<UserOutlined />}>{username}</Button>
            </Dropdown>
            <Button icon={<SettingOutlined />} onClick={() => setConfigVisible(true)}>{t('header.settings')}</Button>
            <Button icon={<SearchOutlined />} onClick={() => setSearchVisible(true)}>{t('header.search')}</Button>
            <Button icon={<ExperimentOutlined />} onClick={() => setMemoryManagerVisible(true)}>{t('header.memoryManagement')}</Button>
            <LanguageSwitcher />
          </Space>
        </div>
      </Header>

      <Content style={{ padding: '24px 50px' }}>
        <div style={{ maxWidth: 1400, margin: '0 auto' }}>
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            items={[
              {
                key: 'project',
                label: <span><RocketOutlined /> {t('tabs.project')}</span>,
                children: <ProjectDevelopment
                  form={form}
                  loading={loading}
                  projectStatus={projectStatus}
                  projectId={projectId}
                  agents={agents}
                  logs={logs}
                  artifacts={artifacts}
                  selectedArtifact={selectedArtifact}
                  currentArtifactContent={currentArtifactContent}
                  outputPath={outputPath}
                  setOutputPath={setOutputPath}
                  outputDir={outputDir}
                  setOutputDir={setOutputDir}
                  selectedTemplate={selectedTemplate}
                  setSelectedTemplate={setSelectedTemplate}
                  useCache={useCache}
                  setUseCache={setUseCache}
                  startProject={startProject}
                  selectArtifact={selectArtifact}
                  projects={projects}
                  setProjectId={setProjectId}
                  setProjectStatus={setProjectStatus}
                  setArtifacts={setArtifacts}
                  setSelectedArtifact={setSelectedArtifact}
                  setCurrentArtifactContent={setCurrentArtifactContent}
                  setProjectResumeVisible={setProjectResumeVisible}
                  handleResumeProject={handleResumeProject}
                  logsRef={logsRef}
                  setAgents={setAgents}
                  addLog={addLog}
                  setLogs={setLogs}
                  AgentPanel={AgentPanel}
                  LogConsole={LogConsole}
                  templateModalVisible={templateModalVisible}
                  setTemplateModalVisible={setTemplateModalVisible}
                  setKnowledgeManagerVisible={setKnowledgeManagerVisible}
                  setRecommendationVisible={setRecommendationVisible}
                  setCollaborationVisible={setCollaborationVisible}
                  initializeProject={initializeProject}
                />
              },
              {
                key: 'tasks',
                label: <span><UnorderedListOutlined /> {t('tabs.tasks')}</span>,
                children: <TaskList />
              },
              {
                key: 'new-features',
                label: <span><SettingOutlined /> {t('tabs.systemManagement')}</span>,
                children: (
                  <SystemManagement 
                    templateModalVisible={templateModalVisible}
                    setTemplateModalVisible={setTemplateModalVisible}
                    templateCreatorVisible={templateCreatorVisible}
                    setTemplateCreatorVisible={setTemplateCreatorVisible}
                    selectedTemplate={selectedTemplate}
                    newFeaturesTabActiveKey={newFeaturesTabActiveKey}
                    handleNewFeaturesTabChange={handleNewFeaturesTabChange}
                    handleSelectTemplate={handleSelectTemplate}
                    form={form}
                  />
                )
              },
              {
                key: 'users',
                label: <span><TeamOutlined /> {t('tabs.userManagement')}</span>,
                children: <UserManagement />
              },
              {
                key: 'profile',
                label: <span><SafetyOutlined /> {t('tabs.profile')}</span>,
                children: <UserProfile username={username} onLogout={handleLogout} />
              }
            ]}
          />
        </div>
      </Content>

      {/* 模态框 */}
      <TemplateCreator visible={templateCreatorVisible} onCancel={() => setTemplateCreatorVisible(false)} onSuccess={(template) => {
        messageHelper.success(`模板 "${template.name}" 创建成功！`)
        setTemplateCreatorVisible(false)
      }} />
      <Modal title={<Space><AppstoreOutlined /><span>{t('modal.selectTemplate')}</span></Space>} open={templateModalVisible} onCancel={() => setTemplateModalVisible(false)} width={1200} footer={null}>
        <TemplateSelector onSelectTemplate={handleSelectTemplate} projectType={form.getFieldValue('projectType')} />
      </Modal>

      {/* 设置弹窗 */}
      <Drawer title={<Space><SettingOutlined /><span>{t('modal.systemSettings')}</span></Space>} placement="right" width={500} onClose={() => setConfigVisible(false)} open={configVisible}>
        <Tabs
          defaultActiveKey="general"
          items={[
            {
              key: 'general',
              label: t('modal.basicSettings'),
              children: (
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Card size="small">
                    <Space direction="vertical" style={{ width: '100%' }}>
                      <div><strong>{t('modal.outputDir')}:</strong></div>
                      <Input
                        value={outputDir}
                        onChange={(e) => setOutputDir(e.target.value)}
                        placeholder={t('modal.outputDir')}
                      />
                      <div style={{ fontSize: '12px', color: '#666' }}>
                        {t('projects.artifacts')} will be saved to this directory
                      </div>
                    </Space>
                  </Card>
                  <Button type="primary" block onClick={async () => {
                    await saveConfig(outputDir)
                    setConfigVisible(false)
                  }}>{t('modal.saveConfig')}</Button>
                </Space>
              )
            },
            {
              key: 'ai',
              label: <span><ApiOutlined />{t('modal.aiConfig')}</span>,
              children: (
                <LLMConfig
                  llmConfig={llmConfig}
                  llmProviders={llmProviders}
                  selectedProvider={selectedProvider}
                  llmConfigured={llmConfigured}
                  testLoading={testLoading}
                  testResult={testResult}
                  onConfigChange={setLlmConfig}
                  onProviderChange={handleProviderChange}
                  onSave={handleLlmConfigSave}
                  onTest={handleTestLlm}
                />
              )
            },
            {
              key: 'security',
              label: <span><SafetyOutlined />{t('security.title')}</span>,
              children: <SecuritySettings projectId={projectId} />
            }
          ]}
        />
      </Drawer>

      {/* 其他弹窗 */}
      <MemoryManager projectId={projectId} visible={memoryManagerVisible} onClose={() => setMemoryManagerVisible(false)} />
      <KnowledgeManager projectId={projectId} visible={knowledgeManagerVisible} onClose={() => setKnowledgeManagerVisible(false)} />
      <RecommendationPanel projectId={projectId} agentName={agents[0]?.name} context="" taskType="" visible={recommendationVisible} onClose={() => setRecommendationVisible(false)} />
      <CollaborationManager projectId={projectId} visible={collaborationVisible} onClose={() => setCollaborationVisible(false)} />
      <AdvancedSearch visible={searchVisible} onClose={() => setSearchVisible(false)} projectId={projectId} />
      <PerformanceMonitor visible={performanceVisible} onClose={() => setPerformanceVisible(false)} />
      <ProjectResume projectId={projectId} visible={projectResumeVisible} onClose={() => setProjectResumeVisible(false)} handleResumeProject={handleResumeProject} />

      <Footer style={{ textAlign: 'center', background: '#f0f2f5' }}>
        {t('footer.copyright')}
      </Footer>
    </Layout>
  )
}

export default App
