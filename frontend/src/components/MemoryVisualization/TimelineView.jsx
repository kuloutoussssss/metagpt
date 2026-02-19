import React from 'react'
import { Spin, Empty, Row, Col, Card, Space, Tag } from 'antd'
import dayjs from 'dayjs'

const TimelineView = ({ memories, loading }) => {
  const getTypeColor = (type) => {
    const colors = {
      context: '#1890ff',
      experience: '#52c41a',
      decision: '#faad14',
      preference: '#722ed1',
      communication: '#eb2f96'
    }
    return colors[type] || '#d9d9d9'
  }

  const getTypeName = (type) => {
    const names = {
      context: '上下文',
      experience: '经验',
      decision: '决策',
      preference: '偏好',
      communication: '通信'
    }
    return names[type] || type
  }

  if (loading) {
    return <Spin spinning={true} />
  }

  if (!memories?.length) {
    return <Empty description="暂无记忆数据" />
  }

  return (
    <div style={{ maxHeight: 500, overflowY: 'auto' }}>
      {memories
        .sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
        .map((mem, index) => (
          <div key={index} style={{ marginBottom: 16 }}>
            <Row gutter={16}>
              <Col span={4}>
                <div style={{ textAlign: 'right', color: '#999', fontSize: 12 }}>
                  {dayjs(mem.created_at).format('YYYY-MM-DD HH:mm')}
                </div>
              </Col>
              <Col span={20}>
                <Card size="small" style={{ borderLeft: `3px solid ${getTypeColor(mem.memory_type)}` }}>
                  <Space direction="vertical" size="small" style={{ width: '100%' }}>
                    <Space>
                      <span style={{ fontWeight: 'bold' }}>{mem.agent_name}</span>
                      <Tag color={getTypeColor(mem.memory_type)}>
                        {getTypeName(mem.memory_type)}
                      </Tag>
                    </Space>
                    <div>{mem.memory_key}</div>
                    <div style={{ color: '#666', fontSize: 12, maxHeight: 60, overflow: 'hidden' }}>
                      {mem.memory_value}
                    </div>
                  </Space>
                </Card>
              </Col>
            </Row>
          </div>
        ))}
    </div>
  )
}

export default TimelineView
