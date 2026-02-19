/**
 * 历史项目列表组件
 * 显示历史项目、状态、操作按钮
 */
import React from 'react';
import { Card, Space, Tag, Button, Row, Col } from 'antd';
import { FolderOutlined, ReloadOutlined } from '@ant-design/icons';

const ProjectHistory = ({ 
  projects = [], 
  onViewDetail, 
  onResumeProject 
}) => {
  if (projects.length === 0) {
    return null;
  }

  return (
    <Card
      title="历史项目"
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
                    {project.status === 'completed' ? '已完成' : '进行中'}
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
                  onClick={() => onViewDetail(project)}
                >
                  查看详情
                </Button>
              </Col>
              <Col>
                <Button
                  type="primary"
                  size="small"
                  icon={<ReloadOutlined />}
                  onClick={() => onResumeProject(project)}
                >
                  恢复/断点续传
                </Button>
              </Col>
            </Row>
          </Card>
        ))}
      </Space>
    </Card>
  );
};

export default ProjectHistory;
