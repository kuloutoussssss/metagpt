import React from 'react'
import { Card, List, Tag, Progress, Space, Button, Collapse } from 'antd'
import { 
  RobotOutlined, 
  CheckCircleOutlined, 
  ClockCircleOutlined,
  LoadingOutlined,
  BookOutlined,
  ThunderboltOutlined,
  TeamOutlined
} from '@ant-design/icons'

const { Panel } = Collapse

const MobileAgentPanel = ({ agents, onAction }) => {
  const getStatusIcon = (status) => {
    const icons = {
      completed: <CheckCircleOutlined style={{ color: '#52c41a' }} />,
      in_progress: <LoadingOutlined style={{ color: '#1890ff' }} />,
      pending: <ClockCircleOutlined style={{ color: '#faad14' }} />,
      failed: <CheckCircleOutlined style={{ color: '#ff4d4f' }} />
    }
    return icons[status] || <ClockCircleOutlined />
  }

  const getStatusText = (status) => {
    const texts = {
      completed: '已完成',
      in_progress: '进行中',
      pending: '待开始',
      failed: '失败'
    }
    return texts[status] || status
  }

  const actions = [
    {
      key: 'knowledge',
      icon: <BookOutlined />,
      label: '知识库',
      color: 'blue'
    },
    {
      key: 'recommendation',
      icon: <ThunderboltOutlined />,
      label: '推荐',
      color: 'orange'
    },
    {
      key: 'collaboration',
      icon: <TeamOutlined />,
      label: '协作',
      color: 'green'
    }
  ]

  return (
    <Collapse 
      defaultActiveKey={['agents']} 
      style={{ marginBottom: 16 }}
    >
      <Panel 
        header={
          <Space>
            <RobotOutlined />
            <span>Agent 状态</span>
            <Tag color="blue">{agents.length}</Tag>
          </Space>
        } 
        key="agents"
      >
        <List
          dataSource={agents}
          renderItem={agent => (
            <Card 
              key={agent.name} 
              size="small" 
              style={{ marginBottom: 8 }}
            >
              <Space direction="vertical" style={{ width: '100%' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Space>
                    {getStatusIcon(agent.status)}
                    <span style={{ fontWeight: 'bold' }}>{agent.name}</span>
                  </Space>
                  <Tag color={agent.status === 'completed' ? 'success' : 'processing'}>
                    {getStatusText(agent.status)}
                  </Tag>
                </div>

                {agent.current_task && (
                  <div style={{ fontSize: 14, color: '#666' }}>
                    当前任务: {agent.current_task}
                  </div>
                )}

                {agent.progress !== undefined && (
                  <div>
                    <Progress 
                      percent={agent.progress} 
                      size="small"
                      status={agent.status === 'completed' ? 'success' : 'active'}
                    />
                  </div>
                )}

                <Space wrap>
                  {actions.map(action => (
                    <Button
                      key={action.key}
                      type="text"
                      icon={action.icon}
                      size="small"
                      onClick={() => onAction(action.key, agent)}
                    >
                      {action.label}
                    </Button>
                  ))}
                </Space>
              </Space>
            </Card>
          )}
        />
      </Panel>
    </Collapse>
  )
}

export default MobileAgentPanel
