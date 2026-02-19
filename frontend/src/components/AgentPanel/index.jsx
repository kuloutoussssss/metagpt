/**
 * AI Agent 状态面板组件
 * 显示Agent列表、状态、任务进度
 */
import React from 'react';
import { Card, Row, Col, Tag, Progress, Space, Button } from 'antd';
import { 
  RobotOutlined, 
  BookOutlined, 
  ThunderboltOutlined, 
  TeamOutlined,
  CheckCircleOutlined,
  SyncOutlined
} from '@ant-design/icons';

const AgentPanel = ({ 
  agents = [], 
  onKnowledgeClick, 
  onRecommendationClick, 
  onCollaborationClick 
}) => {
  // 获取状态标签
  const getStatusTag = (status) => {
    const statusConfig = {
      idle: { color: 'default', icon: null, text: '空闲' },
      working: { color: 'processing', icon: <SyncOutlined spin />, text: '工作中' },
      completed: { color: 'success', icon: <CheckCircleOutlined />, text: '已完成' },
      error: { color: 'error', icon: null, text: '错误' }
    };
    const config = statusConfig[status] || statusConfig.idle;
    return (
      <Tag color={config.color} icon={config.icon}>
        {config.text}
      </Tag>
    );
  };

  if (agents.length === 0) {
    return null;
  }

  return (
    <Card
      title={
        <Space>
          <RobotOutlined />
          <span>AI 开发团队</span>
        </Space>
      }
      extra={
        <Space>
          <Button
            icon={<BookOutlined />}
            onClick={onKnowledgeClick}
            size="small"
          >
            知识库
          </Button>
          <Button
            icon={<ThunderboltOutlined />}
            onClick={onRecommendationClick}
            size="small"
          >
            智能推荐
          </Button>
          <Button
            icon={<TeamOutlined />}
            onClick={onCollaborationClick}
            size="small"
          >
            协作
          </Button>
        </Space>
      }
      style={{ marginTop: 24 }}
    >
      <Row gutter={[16, 16]}>
        {agents.map((agent, index) => (
          <Col span={6} key={`${agent.name}-${agent.role}-${index}`}>
            <Card
              size="small"
              hoverable
              className="agent-card"
            >
              <div style={{ marginBottom: 12 }}>
                <Space>
                  <strong>{agent.name}</strong>
                  <Tag color="blue">{agent.role}</Tag>
                </Space>
              </div>
              <div style={{ marginBottom: 8 }}>
                {getStatusTag(agent.status)}
              </div>
              {agent.currentTask && (
                <div style={{ fontSize: '13px', color: '#666', marginBottom: 8 }}>
                  任务: {agent.currentTask}
                </div>
              )}
              <Progress
                percent={Math.round(agent.progress * 100)}
                status={agent.status === 'error' ? 'exception' : 'active'}
                strokeColor={{
                  '0%': '#108ee9',
                  '100%': '#87d068',
                }}
              />
            </Card>
          </Col>
        ))}
      </Row>
    </Card>
  );
};

export default AgentPanel;
