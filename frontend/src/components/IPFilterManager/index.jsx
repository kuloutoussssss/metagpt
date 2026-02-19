import React, { useState, useEffect } from 'react'
import { Card, List, Button, Input, Space, Tag, Tabs, Popconfirm, Alert } from 'antd'
import { PlusOutlined, DeleteOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import messageHelper from '../../utils/messageHelper'

const IPFilterManager = () => {
  const [loading, setLoading] = useState(false)
  const [whitelist, setWhitelist] = useState([])
  const [blacklist, setBlacklist] = useState([])
  const [newIP, setNewIP] = useState('')
  const [activeTab, setActiveTab] = useState('whitelist')

  const fetchIPFilter = async () => {
    try {
      setLoading(true)
      const response = await axios.get('/api/security/ip-filter')
      setWhitelist(response.data.whitelist || [])
      setBlacklist(response.data.blacklist || [])
    } catch (error) {
      console.error('获取 IP 过滤列表失败:', error)
      messageHelper.error('获取 IP 过滤列表失败', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchIPFilter()
  }, [])

  const validateIP = (ip) => {
    // 简单的 IP 地址验证
    const ipPattern = /^(\d{1,3}\.){3}\d{1,3}$|^([0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}$/
    return ipPattern.test(ip)
  }

  const handleAddIP = async () => {
    if (!newIP.trim()) {
      messageHelper.warning('请输入 IP 地址')
      return
    }

    if (!validateIP(newIP.trim())) {
      messageHelper.error('请输入有效的 IP 地址')
      return
    }

    const listType = activeTab
    const targetList = listType === 'whitelist' ? whitelist : blacklist

    if (targetList.includes(newIP.trim())) {
      messageHelper.warning('该 IP 已存在')
      return
    }

    try {
      setLoading(true)
      await axios.post('/api/security/ip-filter', {
        ip: newIP.trim(),
        list_type: listType
      })
      messageHelper.success(`IP 已添加到${listType === 'whitelist' ? '白名单' : '黑名单'}`)
      setNewIP('')
      fetchIPFilter()
    } catch (error) {
      console.error('添加 IP 失败:', error)
      messageHelper.error(error.response?.data?.detail || '添加 IP 失败', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRemoveIP = async (ip, listType) => {
    try {
      setLoading(true)
      await axios.delete('/api/security/ip-filter', {
        data: {
          ip: ip,
          list_type: listType
        }
      })
      messageHelper.success(`IP 已从${listType === 'whitelist' ? '白名单' : '黑名单'}中移除`)
      fetchIPFilter()
    } catch (error) {
      console.error('移除 IP 失败:', error)
      messageHelper.error(error.response?.data?.detail || '移除 IP 失败', error)
    } finally {
      setLoading(false)
    }
  }

  const renderIPList = (list, listType) => {
    if (list.length === 0) {
      return (
        <Alert
          message={listType === 'whitelist' ? '白名单为空' : '黑名单为空'}
          description={listType === 'whitelist' ? '添加 IP 到白名单以允许访问' : '添加 IP 到黑名单以阻止访问'}
          type="info"
          showIcon
        />
      )
    }

    return (
      <List
        dataSource={list}
        renderItem={(ip) => (
          <List.Item
            actions={[
              <Popconfirm
                key="delete"
                title="确定要移除这个 IP 吗？"
                onConfirm={() => handleRemoveIP(ip, listType)}
                okText="确定"
                cancelText="取消"
              >
                <Button
                  type="text"
                  danger
                  icon={<DeleteOutlined />}
                >
                  移除
                </Button>
              </Popconfirm>
            ]}
          >
            <List.Item.Meta
              avatar={listType === 'whitelist' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> : <CloseCircleOutlined style={{ color: '#ff4d4f' }} />}
              title={
                <Space>
                  <span>{ip}</span>
                  <Tag color={listType === 'whitelist' ? 'green' : 'red'}>
                    {listType === 'whitelist' ? '允许' : '阻止'}
                  </Tag>
                </Space>
              }
            />
          </List.Item>
        )}
      />
    )
  }

  return (
    <Card
      title="IP 白名单/黑名单管理"
      extra={
        <Button onClick={fetchIPFilter} loading={loading}>
          刷新
        </Button>
      }
    >
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'whitelist',
            label: (
              <Space>
                <CheckCircleOutlined />
                白名单
                <Tag color="green">{whitelist.length}</Tag>
              </Space>
            ),
            children: (
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <Space.Compact style={{ width: '100%' }}>
                  <Input
                    placeholder="输入 IP 地址 (如: 192.168.1.1)"
                    value={newIP}
                    onChange={(e) => setNewIP(e.target.value)}
                    onPressEnter={handleAddIP}
                  />
                  <Button
                    type="primary"
                    icon={<PlusOutlined />}
                    onClick={handleAddIP}
                    loading={loading}
                  >
                    添加
                  </Button>
                </Space.Compact>
                {renderIPList(whitelist, 'whitelist')}
              </Space>
            )
          },
          {
            key: 'blacklist',
            label: (
              <Space>
                <CloseCircleOutlined />
                黑名单
                <Tag color="red">{blacklist.length}</Tag>
              </Space>
            ),
            children: (
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <Space.Compact style={{ width: '100%' }}>
                  <Input
                    placeholder="输入 IP 地址 (如: 192.168.1.1)"
                    value={newIP}
                    onChange={(e) => setNewIP(e.target.value)}
                    onPressEnter={handleAddIP}
                  />
                  <Button
                    type="primary"
                    danger
                    icon={<PlusOutlined />}
                    onClick={handleAddIP}
                    loading={loading}
                  >
                    添加
                  </Button>
                </Space.Compact>
                {renderIPList(blacklist, 'blacklist')}
              </Space>
            )
          }
        ]}
      />
    </Card>
  )
}

export default IPFilterManager
