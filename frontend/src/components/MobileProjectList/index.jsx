import React from 'react'
import { List, Card, Tag, Space, Button } from 'antd'
import { 
  FolderOutlined, 
  ClockCircleOutlined,
  RightOutlined
} from '@ant-design/icons'
import StatusTag from '../StatusTag'

const MobileProjectList = ({ projects, onProjectClick }) => {
  return (
    <List
      dataSource={projects}
      renderItem={project => (
        <Card
          key={project.project_id}
          style={{ marginBottom: 12 }}
          hoverable
          onClick={() => onProjectClick(project)}
        >
          <Space direction="vertical" style={{ width: '100%' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Space>
                <FolderOutlined style={{ fontSize: 20 }} />
                <span style={{ fontWeight: 'bold', fontSize: 16 }}>
                  {project.project_id}
                </span>
              </Space>
              <Button type="text" icon={<RightOutlined />} size="small" />
            </div>

            <div style={{ fontSize: 14, color: '#666' }}>
              {project.requirement?.substring(0, 80)}
              {project.requirement?.length > 80 ? '...' : ''}
            </div>

            <Space wrap>
              <Tag icon={<ClockCircleOutlined />} color="blue">
                {project.created_at}
              </Tag>
              <StatusTag status={project.status} />
              {project.project_type && (
                <Tag color="purple">{project.project_type}</Tag>
              )}
            </Space>
          </Space>
        </Card>
      )}
    />
  )
}

export default MobileProjectList
