import { Form, Input, Select, Card, Row, Col, Button, Tag, Space, Divider, Switch, Dropdown, Descriptions, Modal, Popconfirm } from 'antd'
import messageHelper from '../utils/messageHelper'
import { RocketOutlined, FolderOutlined, FileTextOutlined, MoreOutlined, ReloadOutlined, PlayCircleOutlined, AppstoreOutlined, PlusOutlined, DeleteOutlined } from '@ant-design/icons'
import { useI18n } from '../contexts/I18nContext'
import axios from 'axios'
import { useState } from 'react'

const { TextArea } = Input
const { Option } = Select

function ProjectDevelopment({
  form,
  loading,
  projectStatus,
  projectId,
  agents,
  logs,
  artifacts,
  selectedArtifact,
  currentArtifactContent,
  outputPath,
  setOutputPath,
  outputDir,
  setOutputDir,
  selectedTemplate,
  setSelectedTemplate,
  useCache,
  setUseCache,
  startProject,
  selectArtifact,
  projects,
  setProjectId,
  setProjectStatus,
  setArtifacts,
  setSelectedArtifact,
  setCurrentArtifactContent,
  setProjectResumeVisible,
  handleResumeProject,
  logsRef,
  setAgents,
  addLog,
  setLogs,
  AgentPanel,
  LogConsole,
  templateModalVisible,
  setTemplateModalVisible,
  setKnowledgeManagerVisible,
  setRecommendationVisible,
  setCollaborationVisible,
  initializeProject
}) {
  const { t } = useI18n()

  // 添加需求模态框状态
  const [addRequirementModalVisible, setAddRequirementModalVisible] = useState(false)
  const [newRequirement, setNewRequirement] = useState('')
  const [requirementDescription, setRequirementDescription] = useState('')
  const [addLoading, setAddLoading] = useState(false)

  // 清理日志
  const handleCleanupLogs = async () => {
    try {
      setAddLoading(true)
      const response = await axios.post('/api/projects/logs/cleanup')
      messageHelper.success(response.data.message || `已清理 ${response.data.count} 条脏数据日志`)
    } catch (error) {
      console.error('清理日志失败:', error)
      messageHelper.error('清理日志失败', error)
    } finally {
      setAddLoading(false)
    }
  }

  // 处理添加需求
  const handleAddRequirement = async () => {
    if (!newRequirement.trim()) {
      messageHelper.warning('请输入新需求')
      return
    }

    setAddLoading(true)
    try {
      const token = localStorage.getItem('token')
      const response = await axios.post(`/api/projects/${projectId}/requirement`, {
        new_requirement: newRequirement,
        description: requirementDescription
      }, {
        headers: { Authorization: `Bearer ${token}` }
      })

      messageHelper.success('新需求已添加，系统将开始处理')
      setAddRequirementModalVisible(false)
      setNewRequirement('')
      setRequirementDescription('')

      // 刷新项目状态和需求显示
      if (response.data.updated_requirement) {
        form.setFieldValue('requirement', response.data.updated_requirement)
      }

      // 更新项目状态为处理中
      setProjectStatus('processing')
    } catch (error) {
      console.error('添加需求失败:', error)
      messageHelper.error('添加需求失败', error)
    } finally {
      setAddLoading(false)
    }
  }

  return (
    <>
      {/* 项目信息显示区域 */}
      {projectId && (
        <Card
          style={{ marginBottom: 16 }}
          title={
            <Space>
              <FolderOutlined />
              <span>{t('projects.currentProject')}</span>
              <Button
                type="primary"
                size="small"
                icon={<PlusOutlined />}
                onClick={() => setAddRequirementModalVisible(true)}
              >
                添加需求
              </Button>
            </Space>
          }
        >
          <Descriptions column={2} size="small">
            <Descriptions.Item label="Project ID">{projectId}</Descriptions.Item>
            <Descriptions.Item label={t('projects.status.status')}>
              <Tag color={projectStatus === 'completed' ? 'success' : 'processing'}>
                {projectStatus === 'completed' ? t('projects.status.completed') : t('projects.status.processing')}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label={t('projects.techStack')} span={2}>
              {form.getFieldValue('techStack')}
            </Descriptions.Item>
            <Descriptions.Item label={t('projects.projectType')} span={2}>
              {form.getFieldValue('projectType')}
            </Descriptions.Item>
            <Descriptions.Item label={t('projects.requirement')} span={2}>
              <div style={{ maxHeight: '100px', overflow: 'auto', fontSize: '13px', color: '#666' }}>
                {form.getFieldValue('requirement')}
              </div>
            </Descriptions.Item>
          </Descriptions>
        </Card>
      )}

      {/* 项目创建表单 */}
      <Card
        title={
          <Space>
            <RocketOutlined />
            <span>{t('projects.createNew')}</span>
          </Space>
        }
        extra={projectId && (
          <Tag color={projectStatus === 'completed' ? 'success' : 'processing'}>
            {t('projects.currentProject')}: {projectId}
          </Tag>
        )}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={startProject}
          initialValues={{
            techStack: 'Python',
            projectType: t('projects.webApp')
          }}
          disabled={projectStatus === 'processing'}
        >
          <Form.Item label={t('projects.template')}>
            <Space>
              <Button
                icon={<AppstoreOutlined />}
                onClick={() => setTemplateModalVisible(true)}
                disabled={loading || projectStatus === 'processing'}
              >
                {t('projects.selectTemplate')}
              </Button>
              {selectedTemplate && (
                <Tag color="blue" closable onClose={() => setSelectedTemplate(null)}>
                  {selectedTemplate.name}
                </Tag>
              )}
            </Space>
          </Form.Item>

          <Form.Item
            label={t('projects.requirement')}
            name="requirement"
            rules={[{ required: true, message: t('projects.requirement') + ' is required' }]}
          >
            <TextArea
              rows={4}
              placeholder={t('projects.requirementPlaceholder')}
              disabled={loading || projectStatus === 'processing'}
            />
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                label={t('projects.techStack')}
                name="techStack"
                rules={[{ required: true, message: t('projects.techStack') + ' is required' }]}
              >
                <Select placeholder={t('projects.techStack')} disabled={loading || projectStatus === 'processing'}>
                  <Option value="Python">Python</Option>
                  <Option value="Node.js">Node.js</Option>
                  <Option value="Go">Go</Option>
                  <Option value="Java">Java</Option>
                  <Option value="PHP">PHP</Option>
                  <Option value="Ruby">Ruby</Option>
                  <Option value=".NET">.NET</Option>
                  <Option value="React">React (Frontend)</Option>
                  <Option value="Vue">Vue (Frontend)</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                label={t('projects.projectType')}
                name="projectType"
                rules={[{ required: true, message: t('projects.projectType') + ' is required' }]}
              >
                <Select placeholder={t('projects.projectType')} disabled={loading || projectStatus === 'processing'}>
                  <Option value="Web应用">{t('projects.webApp')}</Option>
                  <Option value="移动应用">{t('projects.mobileApp')}</Option>
                  <Option value="API服务">{t('projects.apiService')}</Option>
                  <Option value="数据分析">{t('projects.dataAnalysis')}</Option>
                  <Option value="工具软件">{t('projects.toolSoftware')}</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Form.Item label={t('projects.cacheSettings')}>
            <Space>
              <Switch
                checked={useCache}
                onChange={setUseCache}
                disabled={loading || projectStatus === 'processing'}
              />
              <span>{t('projects.useCache')}</span>
            </Space>
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              icon={<PlayCircleOutlined />}
              loading={loading}
              disabled={projectStatus === 'processing'}
              size="large"
              block
            >
              {projectStatus === 'processing' ? t('projects.processing') : t('projects.start')}
            </Button>
          </Form.Item>
        </Form>
      </Card>

      {/* AI Agent 状态面板 */}
      <AgentPanel
        agents={agents}
        onKnowledgeClick={() => setKnowledgeManagerVisible(true)}
        onRecommendationClick={() => setRecommendationVisible(true)}
        onCollaborationClick={() => setCollaborationVisible(true)}
      />

      {/* 日志控制台 */}
      <LogConsole 
        logs={logs} 
        onClear={() => setLogs([])} 
        logsRef={logsRef}
      />

      {/* 项目成果展示 */}
      {projectStatus === 'completed' && Object.keys(artifacts).length > 0 && (
        <Card
          title={
            <Space>
              <FileTextOutlined />
              <span>{t('projects.artifacts')}</span>
              {outputPath && (
                <Tag icon={<FolderOutlined />} color="green">
                  {t('projects.saveLocation')}: {outputPath}
                </Tag>
              )}
            </Space>
          }
          style={{ marginTop: 24 }}
        >
          <Row gutter={[16, 16]}>
            {Object.entries(artifacts).map(([name]) => (
              <Col span={6} key={name}>
                <Card
                  size="small"
                  hoverable
                  className="artifact-card"
                  onClick={() => selectArtifact(name)}
                  style={{
                    border: selectedArtifact === name ? '2px solid #1890ff' : '1px solid #d9d9d9'
                  }}
                >
                  <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                    <FileTextOutlined style={{ fontSize: '24px', color: '#1890ff' }} />
                    <Dropdown
                      menu={{
                        items: [
                          {
                            key: 'regenerate',
                            icon: <ReloadOutlined />,
                            label: t('common.refresh'),
                            onClick: (e) => {
                              e.stopPropagation()
                              // Handle regeneration if needed
                            }
                          }
                        ]
                      }}
                      trigger={['click']}
                      placement="bottomRight"
                    >
                      <Button
                        type="text"
                        icon={<MoreOutlined />}
                        size="small"
                        onClick={(e) => e.stopPropagation()}
                        style={{ padding: 0 }}
                      />
                    </Dropdown>
                  </Space>
                  <div style={{ fontWeight: 500, marginTop: 8 }}>{name}</div>
                </Card>
              </Col>
            ))}
          </Row>

          {selectedArtifact && (
            <div style={{ marginTop: 24 }}>
              <Divider>{selectedArtifact}</Divider>
              <pre style={{
                backgroundColor: '#1e1e1e',
                color: '#d4d4d4',
                padding: '16px',
                borderRadius: '4px',
                overflow: 'auto',
                maxHeight: '400px',
                fontSize: '14px',
                lineHeight: '1.5'
              }}>
                {currentArtifactContent}
              </pre>
            </div>
          )}
        </Card>
      )}

      {/* 历史项目 */}
      {projects.length > 0 && (
        <Card
          title={t('projects.history')}
          extra={
            <Space>
              <Popconfirm
                title="确认清理"
                description="确定要清理所有历史脏数据日志吗？（如：简单的 agent 名称）"
                onConfirm={handleCleanupLogs}
                okText="确认"
                cancelText="取消"
              >
                <Button
                  type="link"
                  size="small"
                  icon={<DeleteOutlined />}
                  loading={addLoading}
                  danger
                >
                  清理脏数据
                </Button>
              </Popconfirm>
              <Button
                icon={<ReloadOutlined />}
                size="small"
                onClick={() => window.dispatchEvent(new Event('project-refresh'))}
              >
                刷新
              </Button>
            </Space>
          }
          style={{ marginTop: 24 }}
        >
          <Space direction="vertical" style={{ width: '100%' }}>
            {projects.map((project) => (
              <Card
                key={project.project_id}
                size="small"
              >
                <Row align="middle" justify="space-between">
                  <Col>
                    <Space>
                      <strong>{project.project_id}</strong>
                      <Tag color={project.status === 'completed' ? 'success' : 'processing'}>
                        {project.status === 'completed' ? t('projects.status.completed') : t('projects.status.processing')}
                      </Tag>
                      {project.output_path && (
                        <Tag icon={<FolderOutlined />}>
                          {project.output_path}
                        </Tag>
                      )}
                    </Space>
                  </Col>
                  <Col>
                    <span style={{ color: '#666', fontSize: '13px' }}>
                      {new Date(project.created_at).toLocaleString()}
                    </span>
                  </Col>
                </Row>
                <div style={{ marginTop: 8, color: '#666' }}>
                  {project.requirement.substring(0, 80)}
                  {project.requirement.length > 80 ? '...' : ''}
                </div>
                <Row align="middle" justify="space-between" style={{ marginTop: 12 }}>
                  <Col>
                    <Button
                      type="link"
                      size="small"
                      onClick={async () => {
                        const pid = project.project_id
                        // 使用统一的项目初始化函数
                        // 只有进行中的项目才连接 WebSocket，已完成项目只加载历史数据
                        const connectWebSocket = project.status === 'processing'
                        await initializeProject(pid, { loadHistory: true, connectWebSocket })
                      }}
                    >
                      {t('projects.viewDetails')}
                    </Button>
                  </Col>
                  <Col>
                    <Button
                      type="primary"
                      size="small"
                      icon={<ReloadOutlined />}
                      onClick={() => {
                        if (handleResumeProject) {
                          handleResumeProject(project.project_id, false, null)
                        } else {
                          setProjectId(project.project_id)
                          setProjectResumeVisible(true)
                        }
                      }}
                    >
                      {t('projects.resume')}
                    </Button>
                  </Col>
                </Row>
              </Card>
            ))}
          </Space>
        </Card>
      )}

      {/* 添加需求模态框 */}
      <Modal
        title="添加新需求"
        open={addRequirementModalVisible}
        onOk={handleAddRequirement}
        onCancel={() => {
          setAddRequirementModalVisible(false)
          setNewRequirement('')
          setRequirementDescription('')
        }}
        confirmLoading={addLoading}
        width={600}
        okText="添加"
        cancelText="取消"
      >
        <Form layout="vertical">
          <Form.Item label="新需求 *" required>
            <TextArea
              rows={4}
              placeholder="请输入新的功能需求..."
              value={newRequirement}
              onChange={(e) => setNewRequirement(e.target.value)}
            />
          </Form.Item>
          <Form.Item label="需求说明 (可选)">
            <TextArea
              rows={3}
              placeholder="详细描述需求的背景、目标等..."
              value={requirementDescription}
              onChange={(e) => setRequirementDescription(e.target.value)}
            />
          </Form.Item>
        </Form>
        <div style={{ marginTop: 16, padding: 12, background: '#f0f2f5', borderRadius: 4 }}>
          <strong style={{ color: '#1890ff' }}>说明：</strong>
          <ul style={{ margin: '8px 0 0 0', paddingLeft: 20, color: '#666' }}>
            <li>添加需求后，系统将自动分析并创建新任务</li>
            <li>产品经理将分析新需求，架构师评估影响，工程师实现功能</li>
            <li>项目状态将从"已完成"变更为"处理中"</li>
            <li>完成后可继续添加更多需求</li>
          </ul>
        </div>
      </Modal>
    </>
  )
}

export default ProjectDevelopment
