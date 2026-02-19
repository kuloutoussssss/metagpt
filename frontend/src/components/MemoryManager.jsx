import React, { useState, useEffect, useCallback } from 'react'
import { Card, List, Tag, Button, Space, Empty, Modal, Tabs, Statistic, Row, Col, Progress, Alert, Select, Slider, Input } from 'antd'
import { DatabaseOutlined, DeleteOutlined, EyeOutlined, ExperimentOutlined, BookOutlined, ClockCircleOutlined, ThunderboltOutlined, ClearOutlined, NodeIndexOutlined, FolderOutlined } from '@ant-design/icons'
import axios from '../axios_config'
import MemoryVisualization from './MemoryVisualization'
import { useI18n } from '../contexts/I18nContext'
import { getAgentName, getAgentRole, CONVERSATION_ROLE_MAP } from '../constants/agentRoles'
import messageHelper from '../utils/messageHelper'

const { TextArea } = Input

const MemoryManager = ({ projectId: initialProjectId, visible, onClose }) => {
  const { t } = useI18n()
  
  const [memories, setMemories] = useState([])
  const [conversations, setConversations] = useState([])
  const [learnings, setLearnings] = useState({})
  const [loading, setLoading] = useState(false)
  const [selectedMemory, setSelectedMemory] = useState(null)
  const [memoryDetailVisible, setMemoryDetailVisible] = useState(false)
  const [useIntelligentScoring, setUseIntelligentScoring] = useState(false)
  const [visualizationVisible, setVisualizationVisible] = useState(false)
  const [projects, setProjects] = useState([])
  const [currentProjectId, setCurrentProjectId] = useState(null)
  const [addLearningVisible, setAddLearningVisible] = useState(false)
  const [newLearning, setNewLearning] = useState({
    agent_name: '',
    agent_role: '',
    learning_type: 'success_pattern',
    context_pattern: '',
    lesson: '',
    effectiveness_score: 0.8
  })

  // 获取项目列表
  const fetchProjects = useCallback(async () => {
    console.log('[MemoryManager] 开始获取项目列表')
    try {
      const response = await axios.get('/api/projects')
      const projectsList = Array.isArray(response.data) ? response.data : []
      console.log('[MemoryManager] 获取到项目列表:', projectsList)
      setProjects(projectsList)

      setCurrentProjectId(prevId => {
        if (prevId) {
          console.log('[MemoryManager] 已有项目ID，保持不变:', prevId)
          return prevId
        }
        if (!prevId && initialProjectId) {
          console.log('[MemoryManager] 使用初始项目ID:', initialProjectId)
          return initialProjectId
        }
        if (projectsList.length > 0) {
          const firstProject = projectsList[0]
          console.log('[MemoryManager] 使用第一个项目ID:', firstProject.project_id)
          return firstProject.project_id
        }
        return null
      })
    } catch (error) {
      console.error('获取项目列表失败:', error)
      messageHelper.error(t('memory.fetchProjectsFailed'), error)
    }
  }, [t, initialProjectId])

  const fetchMemories = useCallback(async () => {
    console.log('[MemoryManager] 开始获取记忆, currentProjectId:', currentProjectId)
    if (!currentProjectId) {
      console.log('[MemoryManager] currentProjectId 为空，跳过获取记忆')
      return
    }
    setLoading(true)
    try {
      const endpoint = useIntelligentScoring
        ? `/api/projects/${currentProjectId}/memories/scored`
        : `/api/projects/${currentProjectId}/memories`
      console.log('[MemoryManager] 请求端点:', endpoint)
      const response = await axios.get(endpoint)
      console.log('[MemoryManager] 获取到的记忆数据:', response.data)
      setMemories(response.data.memories || [])
    } catch (error) {
      console.error('[MemoryManager] 获取记忆失败:', error)
      messageHelper.error(t('memory.fetchMemoriesFailed'), error)
    } finally {
      setLoading(false)
    }
  }, [currentProjectId, useIntelligentScoring, t])

  const fetchConversations = useCallback(async () => {
    console.log('[MemoryManager] 开始获取对话历史, currentProjectId:', currentProjectId)
    if (!currentProjectId) {
      console.log('[MemoryManager] currentProjectId 为空，跳过获取对话历史')
      return
    }
    setLoading(true)
    try {
      const endpoint = `/api/projects/${currentProjectId}/conversations`
      console.log('[MemoryManager] 请求对话端点:', endpoint)
      const response = await axios.get(endpoint)
      console.log('[MemoryManager] 获取到的对话数据:', response.data)
      setConversations(response.data.conversations || [])
    } catch (error) {
      console.error('[MemoryManager] 获取对话历史失败:', error)
      messageHelper.error(t('memory.fetchConversationsFailed'), error)
    } finally {
      setLoading(false)
    }
  }, [currentProjectId, t])

  const fetchAllLearnings = useCallback(async () => {
    console.log('[MemoryManager] 开始获取所有Agent的学习')
    const agents = ['张明', '李华', '王伟', '刘芳', '赵敏']
    const learningsData = {}

    await Promise.all(agents.map(async (agent) => {
      try {
        const endpoint = `/api/projects/learnings/${agent}`
        console.log(`[MemoryManager] 请求${agent}的学习端点:`, endpoint)
        const response = await axios.get(endpoint)
        console.log(`[MemoryManager] 获取${agent}的学习数据:`, response.data)
        learningsData[agent] = response.data.learnings || []
      } catch (error) {
        console.error(`[MemoryManager] 获取${agent}的学习失败:`, error)
        // 即使失败也设置空数组，避免显示问题
        learningsData[agent] = []
      }
    }))

    console.log('[MemoryManager] 所有学习数据:', learningsData)
    setLearnings(learningsData)
  }, [])

  const clearMemories = async () => {
    if (!currentProjectId) return
    Modal.confirm({
      title: t('memory.confirmClear'),
      content: t('memory.confirmClearDesc'),
      onOk: async () => {
        setLoading(true)
        try {
          await axios.delete(`/api/projects/${currentProjectId}/memories`)
          messageHelper.success(t('memory.memoriesCleared'))
          await fetchMemories()
          await fetchConversations()
        } catch (error) {
          console.error('清除记忆失败:', error)
          messageHelper.error(t('memory.clearMemoriesFailed'), error)
        } finally {
          setLoading(false)
        }
      }
    })
  }

  const updateImportance = async () => {
    setLoading(true)
    try {
      const response = await axios.post('/api/projects/memories/update-importance')
      messageHelper.success(t('memory.importanceUpdated', { count: response.data.updated_count }))
      await fetchMemories()
    } catch (error) {
      console.error('更新重要性失败:', error)
      messageHelper.error(t('memory.updateImportanceFailed'), error)
    } finally {
      setLoading(false)
    }
  }

  const cleanupMemories = async () => {
    Modal.confirm({
      title: t('memory.confirmCleanup'),
      content: t('memory.confirmCleanupDesc'),
      onOk: async () => {
        setLoading(true)
        try {
          const response = await axios.post('/api/projects/memories/cleanup')
          messageHelper.success(t('memory.memoriesCleaned', { count: response.data.deleted_count }))
          await fetchMemories()
        } catch (error) {
          console.error('清理记忆失败:', error)
          messageHelper.error(t('memory.cleanupMemoriesFailed'), error)
        } finally {
          setLoading(false)
        }
      }
    })
  }

  const handleCreateLearning = async () => {
    if (!newLearning.agent_name || !newLearning.agent_role || !newLearning.lesson) {
      messageHelper.error(t('memory.fillRequiredFields'))
      return
    }

    setLoading(true)
    try {
      await axios.post('/api/projects/learnings', newLearning)
      messageHelper.success(t('memory.learningCreated'))
      setAddLearningVisible(false)
      setNewLearning({
        agent_name: '',
        agent_role: '',
        learning_type: 'success_pattern',
        context_pattern: '',
        lesson: '',
        effectiveness_score: 0.8
      })
      await fetchAllLearnings()
    } catch (error) {
      console.error('创建学习失败:', error)
      messageHelper.error(t('memory.createLearningFailed'), error)
    } finally {
      setLoading(false)
    }
  }

  const showMemoryDetail = (memory) => {
    setSelectedMemory(memory)
    setMemoryDetailVisible(true)
  }

  const getMemoryTypeColor = (type) => {
    const colors = {
      context: 'blue',
      experience: 'green',
      decision: 'orange',
      preference: 'purple'
    }
    return colors[type] || 'default'
  }

  const getMemoryTypeName = (type) => {
    const names = {
      context: t('memory.typeContext'),
      experience: t('memory.typeExperience'),
      decision: t('memory.typeDecision'),
      preference: t('memory.typePreference')
    }
    return names[type] || type
  }

  const getMemoryStats = () => {
    const stats = {}
    memories.forEach(mem => {
      const key = mem && mem.memory_type ? mem.memory_type : 'unknown'
      stats[key] = (stats[key] || 0) + 1
    })
    return stats
  }

  useEffect(() => {
    if (visible) {
      fetchProjects()
    }
  }, [visible, initialProjectId, fetchProjects])

  useEffect(() => {
    if (visible && currentProjectId) {
      const fetchData = async () => {
        setLoading(true)
        try {
          await Promise.all([
            fetchMemories(),
            fetchConversations(),
            fetchAllLearnings()
          ])
        } catch (error) {
          console.error('获取数据失败:', error)
        } finally {
          setLoading(false)
        }
      }
      fetchData()
    }
  }, [visible, currentProjectId, useIntelligentScoring, fetchMemories, fetchConversations, fetchAllLearnings])

  const memoryStats = getMemoryStats()

  return (
    <Modal
      title={
        <Space>
          <ExperimentOutlined />
          {t('memory.title')}
          {projects.length > 0 && (
            <Select
              value={currentProjectId}
              onChange={setCurrentProjectId}
              style={{ width: 200 }}
              placeholder={t('memory.selectProject')}
              suffixIcon={<FolderOutlined />}
              options={projects.map(proj => ({
                label: proj.requirement ? proj.requirement.substring(0, 30) + (proj.requirement.length > 30 ? '...' : '') : proj.project_id,
                value: proj.project_id
              }))}
            />
          )}
        </Space>
      }
      open={visible}
      onCancel={onClose}
      width={900}
      footer={[
        <Space key="actions">
          <Button 
            loading={loading}
            onClick={async () => {
              setLoading(true)
              try {
                await Promise.all([
                  fetchMemories(),
                  fetchConversations(),
                  fetchAllLearnings()
                ])
              } catch (error) {
                console.error('刷新失败:', error)
                messageHelper.error(t('memoryManager.refreshFailed'))
              } finally {
                setLoading(false)
              }
            }}
          >
            {t('common.refresh')}
          </Button>
          <Button icon={<NodeIndexOutlined />} onClick={() => setVisualizationVisible(true)}>
            {t('memory.visualization')}
          </Button>
          <Button icon={<ThunderboltOutlined />} onClick={updateImportance}>
            {t('memory.updateImportance')}
          </Button>
          <Button danger icon={<ClearOutlined />} onClick={cleanupMemories}>
            {t('memory.cleanupLowScore')}
          </Button>
          <Button danger onClick={clearMemories} icon={<DeleteOutlined />}>
            {t('memory.clearMemories')}
          </Button>
          <Button type="primary" onClick={onClose}>
            {t('common.close')}
          </Button>
        </Space>
      ]}
    >
      <Tabs
        defaultActiveKey="memories"
        items={[
          {
            key: 'memories',
            label: (
              <span>
                <DatabaseOutlined />
                {t('memory.tabMemories')}
              </span>
            ),
            children: (
              <>
                <Alert
                  message={t('memory.intelligentScoring')}
                  description={
                    <Space>
                      <span>{t('memory.intelligentScoringDesc')}</span>
                      <Button
                        type="link"
                        size="small"
                        onClick={() => setUseIntelligentScoring(!useIntelligentScoring)}
                      >
                        {useIntelligentScoring ? t('memory.disableIntelligentScoring') : t('memory.enableIntelligentScoring')}
                      </Button>
                    </Space>
                  }
                  type="info"
                  showIcon
                  style={{ marginBottom: 16 }}
                />

                <Row gutter={16} style={{ marginBottom: 16 }}>
                  {Object.entries(memoryStats).map(([type, count]) => (
                    <Col span={6} key={type}>
                      <Card size="small">
                        <Statistic
                          title={getMemoryTypeName(type)}
                          value={count}
                          prefix={<BookOutlined />}
                          valueStyle={{ color: getMemoryTypeColor(type) }}
                        />
                      </Card>
                    </Col>
                  ))}
                </Row>

                {memories.length === 0 ? (
                  <Empty description={t('memory.noMemories')} />
                ) : (
                  <List
                    dataSource={memories}
                    loading={loading}
                    renderItem={(memory) => {
                      const memValue = (memory && memory.memory_value) ? String(memory.memory_value) : ''
                      const importance = memory && typeof memory.importance !== 'undefined' ? memory.importance : 0
                      const accessCount = memory && typeof memory.access_count !== 'undefined' ? memory.access_count : 0
                      const intelligentScore = memory && memory.intelligent_score ? memory.intelligent_score : 0
                      return (
                        <List.Item
                          actions={[
                            <Button
                              type="link"
                              icon={<EyeOutlined />}
                              onClick={() => showMemoryDetail(memory)}
                            >
                              {t('memory.view')}
                            </Button>
                          ]}
                        >
                          <List.Item.Meta
                            avatar={<DatabaseOutlined style={{ fontSize: 24, color: '#1890ff' }} />}
                            title={
                              <Space>
                                <Tag color={getMemoryTypeColor(memory && memory.memory_type)}>
                                  {getMemoryTypeName(memory && memory.memory_type)}
                                </Tag>
                                <span>{memory && memory.memory_key}</span>
                                {useIntelligentScoring && (
                                  <Tag color={intelligentScore > 0.7 ? 'success' : intelligentScore > 0.4 ? 'processing' : 'default'}>
                                    {t('memory.score')}: {(intelligentScore * 100).toFixed(0)}%
                                  </Tag>
                                )}
                              </Space>
                            }
                            description={
                              <Space direction="vertical" size="small" style={{ width: '100%' }}>
                                <span style={{ fontSize: 12 }}>
                                  {memValue.substring(0, 100)}
                                  {memValue.length > 100 && '...'}
                                </span>
                                <Space size="small" style={{ width: '100%' }}>
                                  <span style={{ fontSize: 12 }}>
                                    {t('memory.importance')}: {importance}/10
                                  </span>
                                  <span style={{ fontSize: 12 }}>
                                    {t('memory.access')}: {accessCount}{t('memory.times')}
                                  </span>
                                </Space>
                                {useIntelligentScoring && (
                                  <Progress
                                    percent={Math.round(intelligentScore * 100)}
                                    size="small"
                                    status={intelligentScore > 0.7 ? 'success' : intelligentScore > 0.4 ? 'active' : 'exception'}
                                  />
                                )}
                              </Space>
                            }
                          />
                        </List.Item>
                      )
                    }}
                  />
                )}
              </>
            )
          },
          {
            key: 'conversations',
            label: (
              <span>
                <BookOutlined />
                {t('memory.tabConversations')}
              </span>
            ),
            children: (
              <>
                {conversations.length === 0 ? (
                  <Empty description={t('memory.noConversations')} />
                ) : (
                  <List
                    dataSource={conversations}
                    loading={loading}
                    renderItem={(conv) => (
                      <List.Item>
                        <List.Item.Meta
                          title={
                            <Space>
                              <Tag color={conv.role === 'assistant' ? 'blue' : conv.role === 'user' ? 'green' : 'gray'}>
                                {CONVERSATION_ROLE_MAP[conv.role] || conv.role}
                              </Tag>
                              <span>{getAgentName(conv.agent_name)}</span>
                            </Space>
                          }
                          description={
                            <Space direction="vertical" size="small">
                              <div style={{ maxHeight: 100, overflowY: 'auto' }}>
                                {conv.content}
                              </div>
                              <Space size="small">
                                <ClockCircleOutlined />
                                <span style={{ fontSize: 12 }}>
                                  {conv.created_at ? new Date(conv.created_at).toLocaleString() : ''}
                                </span>
                              </Space>
                            </Space>
                          }
                        />
                      </List.Item>
                    )}
                  />
                )}
              </>
            )
          },
          {
            key: 'learnings',
            label: (
              <span>
                <ExperimentOutlined />
                {t('memory.tabLearnings')}
              </span>
            ),
            children: (
              <Space direction="vertical" style={{ width: '100%' }} size="large">
                <Card size="small" title={t('memory.manualAddLearning')}>
                  <Button type="primary" onClick={() => setAddLearningVisible(true)}>
                    {t('memory.addLearning')}
                  </Button>
                </Card>
                {Object.keys(learnings).length === 0 ? (
                  <Empty description={t('memory.noLearnings')} />
                ) : (
                  Object.entries(learnings).map(([agentName, agentLearnings]) => (
                    <Card key={agentName} size="small" title={getAgentName(agentName)}>
                      {(!agentLearnings || agentLearnings.length === 0) ? (
                        <Empty description={t('memory.noLearnings')} image={Empty.PRESENTED_IMAGE_SIMPLE} />
                      ) : (
                        <List
                          dataSource={agentLearnings}
                          renderItem={(learning) => (
                            <List.Item>
                              <List.Item.Meta
                                title={
                                  <Space>
                                    <Tag color={learning && learning.learning_type === 'success_pattern' ? 'green' : 'orange'}>
                                      {learning && learning.learning_type === 'success_pattern' ? t('memory.learningTypeSuccess') :
                                       learning && learning.learning_type === 'error_avoidance' ? t('memory.learningTypeError') : t('memory.learningTypeBestPractice')}
                                    </Tag>
                                  </Space>
                                }
                                description={
                                  <Space direction="vertical" size="small">
                                    <div>{learning && learning.lesson}</div>
                                    <Space size="small">
                                      <span style={{ fontSize: 12 }}>
                                        {t('memory.effectiveness')}: {((learning && learning.effectiveness_score) ? (learning.effectiveness_score * 100) : 0).toFixed(0)}%
                                      </span>
                                      <span style={{ fontSize: 12 }}>
                                        {t('memory.usage')}: {learning && learning.usage_count ? learning.usage_count : 0}{t('memory.times')}
                                      </span>
                                    </Space>
                                  </Space>
                                }
                              />
                            </List.Item>
                          )}
                        />
                      )}
                    </Card>
                  ))
                )}
              </Space>
            )
          }
        ]}
      />

      <Modal
        title={t('memory.memoryDetail')}
        open={memoryDetailVisible}
        onCancel={() => setMemoryDetailVisible(false)}
        footer={[
          <Button key="close" type="primary" onClick={() => setMemoryDetailVisible(false)}>
            {t('common.close')}
          </Button>
        ]}
      >
        {selectedMemory && (
          <Space direction="vertical" style={{ width: '100%' }} size="large">
            <div>
              <div style={{ marginBottom: 8 }}>{t('memory.memoryType')}</div>
              <Tag color={getMemoryTypeColor(selectedMemory.memory_type)}>
                {getMemoryTypeName(selectedMemory.memory_type)}
              </Tag>
            </div>

            <div>
              <div style={{ marginBottom: 8 }}>{t('memory.memoryKey')}</div>
              <div>{selectedMemory.memory_key}</div>
            </div>

            <div>
              <div style={{ marginBottom: 8 }}>{t('memory.memoryValue')}</div>
              <div style={{ maxHeight: 300, overflowY: 'auto', padding: 12, background: '#f5f5f5' }}>
                {(selectedMemory.memory_value || '')}
              </div>
            </div>

            <Row gutter={16}>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title={t('memory.importance')}
                    value={typeof selectedMemory.importance !== 'undefined' ? selectedMemory.importance : 0}
                    suffix="/10"
                    valueStyle={{ color: selectedMemory.importance >= 7 ? '#52c41a' : '#faad14' }}
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title={t('memory.accessCount')}
                    value={typeof selectedMemory.access_count !== 'undefined' ? selectedMemory.access_count : 0}
                    valueStyle={{ color: '#1890ff' }}
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card size="small">
                  <Statistic
                    title={t('memory.createdAt')}
                    value={selectedMemory.created_at ? new Date(selectedMemory.created_at).toLocaleDateString() : ''}
                    valueStyle={{ fontSize: 14 }}
                  />
                </Card>
              </Col>
            </Row>
          </Space>
        )}
      </Modal>

      <Modal
        title={t('memory.visualization')}
        open={visualizationVisible}
        onCancel={() => setVisualizationVisible(false)}
        footer={[
          <Button key="close" type="primary" onClick={() => setVisualizationVisible(false)}>
            {t('common.close')}
          </Button>
        ]}
        width={900}
      >
        <MemoryVisualization
          projectId={currentProjectId}
          visible={visualizationVisible}
          onClose={() => setVisualizationVisible(false)}
        />
      </Modal>

      <Modal
        title={t('memory.createLearning')}
        open={addLearningVisible}
        onCancel={() => setAddLearningVisible(false)}
        onOk={handleCreateLearning}
        confirmLoading={loading}
        width={600}
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <label>{t('memory.agentName')} *</label>
            <Select
              style={{ width: '100%', marginTop: 8 }}
              value={newLearning.agent_name}
              onChange={(value) => setNewLearning({ ...newLearning, agent_name: value })}
              options={[
                { label: '张明', value: '张明' },
                { label: '李华', value: '李华' },
                { label: '王伟', value: '王伟' },
                { label: '刘芳', value: '刘芳' },
                { label: '赵敏', value: '赵敏' }
              ]}
            />
          </div>
          <div>
            <label>{t('memory.agentRole')} *</label>
            <Select
              style={{ width: '100%', marginTop: 8 }}
              value={newLearning.agent_role}
              onChange={(value) => setNewLearning({ ...newLearning, agent_role: value })}
              options={[
                { label: '产品经理', value: '产品经理' },
                { label: '架构师', value: '架构师' },
                { label: '工程师', value: '工程师' },
                { label: '代码审查员', value: '代码审查员' },
                { label: '项目经理', value: '项目经理' }
              ]}
            />
          </div>
          <div>
            <label>{t('memory.learningType')}</label>
            <Select
              style={{ width: '100%', marginTop: 8 }}
              value={newLearning.learning_type}
              onChange={(value) => setNewLearning({ ...newLearning, learning_type: value })}
              options={[
                { label: t('memory.learningTypeSuccess'), value: 'success_pattern' },
                { label: t('memory.learningTypeError'), value: 'error_avoidance' },
                { label: t('memory.learningTypeBestPractice'), value: 'best_practice' }
              ]}
            />
          </div>
          <div>
            <label>{t('memory.contextPattern')}</label>
            <TextArea
              style={{ marginTop: 8 }}
              value={newLearning.context_pattern}
              onChange={(e) => setNewLearning({ ...newLearning, context_pattern: e.target.value })}
              placeholder={t('memory.contextPatternPlaceholder')}
              rows={2}
            />
          </div>
          <div>
            <label>{t('memory.lessonContent')} *</label>
            <TextArea
              style={{ marginTop: 8 }}
              value={newLearning.lesson}
              onChange={(e) => setNewLearning({ ...newLearning, lesson: e.target.value })}
              placeholder={t('memory.lessonPlaceholder')}
              rows={3}
            />
          </div>
          <div>
            <label>{t('memory.effectivenessScore')}: {(newLearning.effectiveness_score * 100).toFixed(0)}%</label>
            <Slider
              style={{ marginTop: 8 }}
              min={0}
              max={1}
              step={0.1}
              value={newLearning.effectiveness_score}
              onChange={(value) => setNewLearning({ ...newLearning, effectiveness_score: value })}
            />
          </div>
        </Space>
      </Modal>
    </Modal>
  )
}

export default MemoryManager
