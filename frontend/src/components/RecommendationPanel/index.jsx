import React, { useState, useEffect } from 'react'
import { Card, List, Tag, Button, Space, Empty, Spin, Tabs, Modal } from 'antd'
import { ThunderboltOutlined, BookOutlined, DatabaseOutlined, ProjectOutlined, ReloadOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import messageHelper from '../../utils/messageHelper'

const RecommendationPanel = ({ projectId, agentName, context, taskType, visible, onClose }) => {
  const [loading, setLoading] = useState(false)
  const [knowledgeRecs, setKnowledgeRecs] = useState([])
  const [memoryRecs, setMemoryRecs] = useState([])
  const [projectRecs, setProjectRecs] = useState([])

  const fetchRecommendations = async () => {
    if (!projectId || !visible) return
    setLoading(true)
    try {
      const [knowledgeRes, memoryRes, projectRes] = await Promise.all([
        axios.post('/api/recommendations/knowledge', {
          project_id: projectId,
          agent_name: agentName,
          context,
          task_type: taskType
        }),
        axios.post('/api/recommendations/memories', {
          project_id: projectId,
          agent_name: agentName,
          context,
          task_type: taskType
        }),
        axios.post('/api/recommendations/similar-projects', {
          project_id: projectId
        })
      ])

      setKnowledgeRecs(knowledgeRes.data.recommendations || [])
      setMemoryRecs(memoryRes.data.recommendations || [])
      setProjectRecs(projectRes.data.recommendations || [])
    } catch (error) {
      console.error('获取推荐失败:', error)
      messageHelper.error('获取推荐失败', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRecommendations()
  }, [projectId, agentName, context, taskType, visible])

  if (!visible) return null

  return (
    <Modal
      title={
        <Space>
          <ThunderboltOutlined />
          智能推荐
        </Space>
      }
      open={visible}
      onCancel={onClose}
      width={900}
      footer={[
        <Button key="close" type="primary" onClick={onClose}>
          关闭
        </Button>
      ]}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        <Card
          size="small"
          extra={
        <Button
          icon={<ReloadOutlined />}
          onClick={fetchRecommendations}
          size="small"
        >
          刷新
        </Button>
      }
      size="small"
    >
      <Spin spinning={loading}>
        <Tabs
          defaultActiveKey="knowledge"
          items={[
            {
              key: 'knowledge',
              label: (
                <span>
                  <BookOutlined />
                  知识推荐
                </span>
              ),
              children: knowledgeRecs.length === 0 ? (
                <Empty description="暂无推荐" />
              ) : (
                <List
                  dataSource={knowledgeRecs}
                  renderItem={item => (
                    <List.Item>
                      <List.Item.Meta
                        title={
                          <Space>
                            <span>{item.title}</span>
                            <Tag color="blue">{item.category}</Tag>
                          </Space>
                        }
                        description={
                          <div style={{ maxHeight: 60, overflow: 'hidden' }}>
                            {item.content}
                          </div>
                        }
                      />
                    </List.Item>
                  )}
                />
              )
            },
            {
              key: 'memory',
              label: (
                <span>
                  <DatabaseOutlined />
                  记忆推荐
                </span>
              ),
              children: memoryRecs.length === 0 ? (
                <Empty description="暂无推荐" />
              ) : (
                <List
                  dataSource={memoryRecs}
                  renderItem={item => (
                    <List.Item>
                      <List.Item.Meta
                        title={
                          <Space>
                            <span>{item.memory_key}</span>
                            <Tag color="green">{item.memory_type}</Tag>
                          </Space>
                        }
                        description={
                          <div style={{ maxHeight: 60, overflow: 'hidden' }}>
                            {item.memory_value}
                          </div>
                        }
                      />
                    </List.Item>
                  )}
                />
              )
            },
            {
              key: 'project',
              label: (
                <span>
                  <ProjectOutlined />
                  相似项目
                </span>
              ),
              children: projectRecs.length === 0 ? (
                <Empty description="暂无推荐" />
              ) : (
                <List
                  dataSource={projectRecs}
                  renderItem={item => (
                    <List.Item>
                      <List.Item.Meta
                        title={
                          <Space>
                            <span>{item.project_id}</span>
                            <Tag color="orange">{item.project_type}</Tag>
                          </Space>
                        }
                        description={
                          <div style={{ maxHeight: 60, overflow: 'hidden' }}>
                            {item.requirement}
                          </div>
                        }
                      />
                    </List.Item>
                  )}
                />
              )
            }
          ]}
        />
      </Spin>
      </Card>
      </Space>
    </Modal>
  )
}

export default RecommendationPanel
