import React, { useState, useEffect, useMemo, useCallback } from 'react'
import { Card, Tabs, Space, Select, DatePicker, Button, Spin } from 'antd'
import { LineChartOutlined, NodeIndexOutlined, ReloadOutlined, FilterOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import dayjs from 'dayjs'
import TimelineView from './TimelineView'
import RelationshipGraph from './RelationshipGraph'
import messageHelper from '../../utils/messageHelper'

const { RangePicker } = DatePicker

const MemoryVisualization = React.memo(({ projectId, visible, onClose }) => {
  const [activeTab, setActiveTab] = useState('timeline')
  const [loading, setLoading] = useState(false)
  const [memories, setMemories] = useState([])
  const [dateRange, setDateRange] = useState(null)
  const [selectedType, setSelectedType] = useState('all')
  const [selectedAgent, setSelectedAgent] = useState('all')

  const fetchMemories = useCallback(async () => {
    if (!projectId) return
    setLoading(true)
    try {
      const response = await axios.get(`/api/projects/${projectId}/memories`)
      setMemories(response.data.memories || [])
    } catch (error) {
      console.error('获取记忆失败:', error)
      messageHelper.error('获取记忆失败')
    } finally {
      setLoading(false)
    }
  }, [projectId])

  const filteredMemories = useMemo(() => {
    let filtered = [...memories]

    if (selectedType !== 'all') {
      filtered = filtered.filter(mem => mem.memory_type === selectedType)
    }

    if (selectedAgent !== 'all') {
      filtered = filtered.filter(mem => mem.agent_name === selectedAgent)
    }

    if (dateRange && dateRange.length === 2) {
      const [start, end] = dateRange
      filtered = filtered.filter(mem => {
        const memDate = dayjs(mem.created_at)
        return memDate.isAfter(start.startOf('day')) && memDate.isBefore(end.endOf('day'))
      })
    }

    return filtered
  }, [memories, dateRange, selectedType, selectedAgent])

  useEffect(() => {
    if (visible) {
      fetchMemories()
    }
  }, [visible, fetchMemories])

  const agents = useMemo(() => [...new Set(memories.map(m => m.agent_name))], [memories])
  const memoryTypes = useMemo(() => [...new Set(memories.map(m => m.memory_type))], [memories])

  return (
    <Card
      title={
        <Space>
          <NodeIndexOutlined />
          记忆可视化
        </Space>
      }
      extra={
        <Space>
          <Select
            value={selectedAgent}
            onChange={setSelectedAgent}
            style={{ width: 120 }}
            placeholder="选择Agent"
          >
            <Select.Option value="all">全部Agent</Select.Option>
            {agents.map(agent => (
              <Select.Option key={agent} value={agent}>{agent}</Select.Option>
            ))}
          </Select>
          <Select
            value={selectedType}
            onChange={setSelectedType}
            style={{ width: 120 }}
            placeholder="选择类型"
          >
            <Select.Option value="all">全部类型</Select.Option>
            {memoryTypes.map(type => (
              <Select.Option key={type} value={type}>{type}</Select.Option>
            ))}
          </Select>
          <RangePicker
            value={dateRange}
            onChange={setDateRange}
            placeholder={['开始日期', '结束日期']}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchMemories}>
            刷新
          </Button>
        </Space>
      }
    >
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'timeline',
            label: (
              <span>
                <LineChartOutlined />
                时间轴视图
              </span>
            ),
            children: <TimelineView memories={filteredMemories} loading={loading} />
          },
          {
            key: 'graph',
            label: (
              <span>
                <NodeIndexOutlined />
                关系图谱
              </span>
            ),
            children: <RelationshipGraph memories={filteredMemories} loading={loading} />
          }
        ]}
      />
    </Card>
  )
})

export default MemoryVisualization
