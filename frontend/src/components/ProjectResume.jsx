import { useState } from 'react'
import { Modal, Button, List, Tag, Space, Alert, Input, Empty, Descriptions, Progress } from 'antd'
import { 
  ReloadOutlined, 
  SaveOutlined, 
  DeleteOutlined, 
  ClockCircleOutlined,
  CheckCircleOutlined,
  InfoCircleOutlined
} from '@ant-design/icons'
import axios from 'axios'
import messageHelper from '../utils/messageHelper'

const ProjectResume = ({ projectId, visible, onClose, handleResumeProject }) => {
  const [checkpoints, setCheckpoints] = useState([])
  const [loading, setLoading] = useState(false)
  const [resuming, setResuming] = useState(false)
  const [newCheckpointName, setNewCheckpointName] = useState('')
  const [showCreateCheckpoint, setShowCreateCheckpoint] = useState(false)

  // 加载检查点列表
  const loadCheckpoints = async () => {
    if (!projectId) return

    setLoading(true)
    try {
      const response = await axios.get(`/api/projects/${projectId}/checkpoints`)
      setCheckpoints(response.data.checkpoints || [])
    } catch (error) {
      console.error('加载检查点失败:', error)
      messageHelper.error('加载检查点失败', error)
    } finally {
      setLoading(false)
    }
  }

  // 创建新检查点
  const handleCreateCheckpoint = async () => {
    if (!newCheckpointName.trim()) {
      messageHelper.warning('请输入检查点名称')
      return
    }

    try {
      await axios.post(`/api/projects/${projectId}/checkpoints/${newCheckpointName}`)
      messageHelper.success('检查点创建成功')
      setNewCheckpointName('')
      setShowCreateCheckpoint(false)
      await loadCheckpoints()
    } catch (error) {
      console.error('创建检查点失败:', error)
      messageHelper.error('创建检查点失败', error)
    }
  }

  // 从检查点恢复
  const handleResumeFromCheckpoint = async (checkpointName) => {
    setResuming(true)
    try {
      if (handleResumeProject) {
        await handleResumeProject(projectId, true, checkpointName)
      } else {
        const response = await axios.post(`/api/projects/${projectId}/resume`, null, {
          params: {
            from_checkpoint: true,
            checkpoint_name: checkpointName
          }
        })
        messageHelper.success('项目恢复已启动')
      }
      onClose()
    } catch (error) {
      console.error('恢复项目失败:', error)
      messageHelper.error('恢复项目失败', error)
    } finally {
      setResuming(false)
    }
  }

  // 从头开始
  const handleResumeFromStart = async () => {
    setResuming(true)
    try {
      if (handleResumeProject) {
        await handleResumeProject(projectId, false, null)
      } else {
        const response = await axios.post(`/api/projects/${projectId}/resume`, null, {
          params: {
            from_checkpoint: false
          }
        })
        messageHelper.success('项目已从头开始')
      }
      onClose()
    } catch (error) {
      console.error('恢复项目失败:', error)
      messageHelper.error('恢复项目失败', error)
    } finally {
      setResuming(false)
    }
  }

  // 删除检查点
  const handleDeleteCheckpoint = async (checkpointId) => {
    try {
      await axios.delete(`/api/projects/${projectId}/checkpoints/${checkpointId}`)
      messageHelper.success('检查点已删除')
      await loadCheckpoints()
    } catch (error) {
      console.error('删除检查点失败:', error)
      messageHelper.error('删除检查点失败', error)
    }
  }

  // 当模态框打开时加载检查点
  const handleOpen = () => {
    loadCheckpoints()
  }

  return (
    <Modal
      title={
        <Space>
          <ReloadOutlined />
          <span>项目恢复 / 断点续传</span>
        </Space>
      }
      open={visible}
      onOpenChange={handleOpen}
      onCancel={onClose}
      footer={null}
      width={800}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <Alert
          message="项目恢复功能说明"
          description="您可以创建检查点来保存项目进度，当项目执行失败或中断时，可以从检查点继续执行，无需从头开始。"
          type="info"
          showIcon
          icon={<InfoCircleOutlined />}
        />

        {/* 创建检查点 */}
        <div>
          <Space>
            <Button
              type="primary"
              icon={<SaveOutlined />}
              onClick={() => setShowCreateCheckpoint(!showCreateCheckpoint)}
            >
              {showCreateCheckpoint ? '取消创建' : '创建检查点'}
            </Button>
            <Button
              icon={<ReloadOutlined />}
              onClick={handleResumeFromStart}
              loading={resuming}
              disabled={resuming}
            >
              从头开始
            </Button>
          </Space>

          {showCreateCheckpoint && (
            <Space.Compact style={{ marginTop: 16, display: 'flex', width: '100%' }}>
              <Input
                placeholder="输入检查点名称"
                value={newCheckpointName}
                onChange={(e) => setNewCheckpointName(e.target.value)}
                onPressEnter={handleCreateCheckpoint}
              />
              <Button type="primary" onClick={handleCreateCheckpoint}>
                保存
              </Button>
            </Space.Compact>
          )}
        </div>

        {/* 检查点列表 */}
        <div>
          <h3>可用检查点 ({checkpoints.length})</h3>
          {loading ? (
            <Empty description="加载中..." />
          ) : checkpoints.length === 0 ? (
            <Empty description="暂无检查点" />
          ) : (
            <List
              dataSource={checkpoints}
              renderItem={(checkpoint) => (
                <List.Item
                  actions={[
                    <Button
                      type="primary"
                      icon={<ReloadOutlined />}
                      onClick={() => handleResumeFromCheckpoint(checkpoint.checkpoint_name)}
                      loading={resuming}
                      disabled={resuming}
                    >
                      从此恢复
                    </Button>,
                    <Button
                      danger
                      icon={<DeleteOutlined />}
                      onClick={() => handleDeleteCheckpoint(checkpoint.id)}
                    >
                      删除
                    </Button>
                  ]}
                >
                  <List.Item.Meta
                    avatar={<SaveOutlined style={{ fontSize: 24, color: '#1890ff' }} />}
                    title={
                      <Space>
                        <strong>{checkpoint.checkpoint_name}</strong>
                        <Tag color="blue">{checkpoint.project_status}</Tag>
                      </Space>
                    }
                    description={
                      <Space direction="vertical" size="small">
                        <Space>
                          <ClockCircleOutlined />
                          <span>{new Date(checkpoint.created_at).toLocaleString()}</span>
                        </Space>
                        <div>
                          已完成 Agent: <Tag color="success">{checkpoint.completed_agents?.length || 0}</Tag>
                        </div>
                        {checkpoint.completed_agents && checkpoint.completed_agents.length > 0 && (
                          <Space wrap>
                            {checkpoint.completed_agents.map((agent, idx) => (
                              <Tag key={idx} color="blue" icon={<CheckCircleOutlined />}>
                                {agent}
                              </Tag>
                            ))}
                          </Space>
                        )}
                      </Space>
                    }
                  />
                </List.Item>
              )}
            />
          )}
        </div>

        {/* 快照信息 */}
        {checkpoints.length > 0 && checkpoints[0].snapshot_data && (
          <div>
            <h3>项目快照信息</h3>
            <Descriptions bordered size="small" column={2}>
              <Descriptions.Item label="项目状态">
                {checkpoints[0].snapshot_data.status}
              </Descriptions.Item>
              <Descriptions.Item label="技术栈">
                {checkpoints[0].snapshot_data.tech_stack}
              </Descriptions.Item>
              <Descriptions.Item label="项目类型" span={2}>
                {checkpoints[0].snapshot_data.project_type}
              </Descriptions.Item>
              <Descriptions.Item label="生成文件数" span={2}>
                {checkpoints[0].snapshot_data.artifacts_count || 0}
              </Descriptions.Item>
            </Descriptions>
          </div>
        )}
      </Space>
    </Modal>
  )
}

export default ProjectResume
