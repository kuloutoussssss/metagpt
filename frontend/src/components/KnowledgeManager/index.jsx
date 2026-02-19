import React, { useState, useEffect } from 'react'
import { Card, List, Input, Select, AutoComplete, Button, Space, Tag, Modal, Empty, Popconfirm } from 'antd'
import { SearchOutlined, PlusOutlined, EditOutlined, DeleteOutlined, HistoryOutlined, BookOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import messageHelper from '../../utils/messageHelper'

const { TextArea } = Input

const KnowledgeManager = ({ projectId: propProjectId, visible, onClose }) => {
  const [items, setItems] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(false)
  const [searchKeyword, setSearchKeyword] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('all')
  const [editModalVisible, setEditModalVisible] = useState(false)
  const [historyModalVisible, setHistoryModalVisible] = useState(false)
  const [selectedItem, setSelectedItem] = useState(null)
  const [itemHistory, setItemHistory] = useState([])
  const [projects, setProjects] = useState([])
  const [selectedProjectId, setSelectedProjectId] = useState(propProjectId || null)

  const [formData, setFormData] = useState({
    title: '',
    content: '',
    category: '',
    tags: []
  })

  const fetchItems = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      setItems([])
      return
    }
    setLoading(true)
    try {
      const response = await axios.post('/api/knowledge/items/search', {
        project_id: pid,
        keyword: searchKeyword || undefined,
        category: selectedCategory !== 'all' ? selectedCategory : undefined,
        limit: 50
      })
      const items = (response.data.results || []).map(item => ({
        ...item,
        tags: typeof item.tags === 'string' ? item.tags.split(',').filter(t => t.trim()) : item.tags
      }))
      setItems(items)
    } catch (error) {
      console.error('获取知识库失败:', error)
      messageHelper.error('获取知识库失败', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchCategories = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) return
    try {
      const response = await axios.get('/api/knowledge/categories', {
        params: { project_id: pid }
      })
      setCategories(response.data.categories || [])
    } catch (error) {
      console.error('获取分类失败:', error)
    }
  }

  const fetchProjects = async () => {
    try {
      const response = await axios.get('/api/projects')
      setProjects(response.data.projects || [])
    } catch (error) {
      console.error('获取项目列表失败:', error)
    }
  }

  const handleCreate = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      messageHelper.warning('请先选择项目')
      return
    }
    try {
      await axios.post('/api/knowledge/items', {
        project_id: pid,
        ...formData
      })
      messageHelper.success('创建成功')
      setEditModalVisible(false)
      resetForm()
      fetchItems()
      fetchCategories()
    } catch (error) {
      console.error('创建失败:', error)
      messageHelper.error('创建失败', error)
    }
  }

  const handleUpdate = async () => {
    if (!selectedItem) return
    const pid = selectedProjectId || propProjectId
    try {
      await axios.put(`/api/knowledge/items/${selectedItem.id}`, {
        project_id: pid,
        ...formData
      })
      messageHelper.success('更新成功')
      setEditModalVisible(false)
      resetForm()
      setSelectedItem(null)
      fetchItems()
    } catch (error) {
      console.error('更新失败:', error)
      messageHelper.error('更新失败', error)
    }
  }

  const handleDelete = async (itemId) => {
    try {
      await axios.delete(`/api/knowledge/items/${itemId}`)
      messageHelper.success('删除成功')
      fetchItems()
    } catch (error) {
      console.error('删除失败:', error)
      messageHelper.error('删除失败', error)
    }
  }

  const showHistory = async (item) => {
    try {
      const response = await axios.get(`/api/knowledge/history/${item.id}`)
      setItemHistory(response.data.history || [])
      setSelectedItem(item)
      setHistoryModalVisible(true)
    } catch (error) {
      console.error('获取历史失败:', error)
      messageHelper.error('获取历史失败')
    }
  }

  const openEditModal = (item = null) => {
    if (item) {
      setSelectedItem(item)
      setFormData({
        title: item.title,
        content: item.content,
        category: item.category,
        tags: typeof item.tags === 'string' ? item.tags.split(',').filter(t => t.trim()) : (item.tags || [])
      })
    } else {
      resetForm()
    }
    setEditModalVisible(true)
  }

  const resetForm = () => {
    setFormData({
      title: '',
      content: '',
      category: '',
      tags: []
    })
  }

  useEffect(() => {
    if (visible) {
      fetchProjects()
      if (!propProjectId && projects.length > 0) {
        setSelectedProjectId(projects[0].project_id)
      }
      fetchItems()
      fetchCategories()
    }
  }, [visible, selectedProjectId, propProjectId, searchKeyword, selectedCategory])

  return (
    <Modal
      title={
        <Space>
          <BookOutlined />
          知识库管理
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
        {/* 项目选择 */}
        {!propProjectId && (
          <Card size="small" title="选择项目">
            <Select
              value={selectedProjectId}
              onChange={setSelectedProjectId}
              style={{ width: '100%' }}
              placeholder="请选择项目"
              loading={loading}
            >
              {projects.map(project => (
                <Option key={project.project_id} value={project.project_id}>
                  {project.project_id} - {project.requirement?.substring(0, 50)}...
                </Option>
              ))}
            </Select>
          </Card>
        )}

        {/* 搜索和筛选 */}
        <Card size="small">
          <Space style={{ width: '100%' }}>
            <Input
              placeholder="搜索关键词"
              prefix={<SearchOutlined />}
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
              style={{ width: 200 }}
              allowClear
            />
            <Select
              value={selectedCategory}
              onChange={setSelectedCategory}
              style={{ width: 150 }}
            >
              <Option value="all">全部分类</Option>
              {categories.map(cat => (
                <Option key={cat} value={cat}>{cat}</Option>
              ))}
            </Select>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => openEditModal()}>
              新建知识项
            </Button>
          </Space>
        </Card>

        {/* 知识项列表 */}
        <List
          loading={loading}
          dataSource={items}
          renderItem={item => (
            <List.Item
              actions={[
                <Button
                  type="link"
                  icon={<HistoryOutlined />}
                  onClick={() => showHistory(item)}
                >
                  历史
                </Button>,
                <Button
                  type="link"
                  icon={<EditOutlined />}
                  onClick={() => openEditModal(item)}
                >
                  编辑
                </Button>,
                <Popconfirm
                  title="确认删除"
                  description="确定要删除这条知识吗？"
                  onConfirm={() => handleDelete(item.id)}
                  okText="确定"
                  cancelText="取消"
                >
                  <Button type="link" danger icon={<DeleteOutlined />}>
                    删除
                  </Button>
                </Popconfirm>
              ]}
            >
              <List.Item.Meta
                title={
                  <Space>
                    <span>{item.title}</span>
                    <Tag color="blue">{item.category}</Tag>
                    <Tag>v{item.version}</Tag>
                  </Space>
                }
                description={
                  <Space direction="vertical" size="small">
                    <div style={{ maxHeight: 60, overflow: 'hidden' }}>
                      {item.content}
                    </div>
                    {item.tags && item.tags.length > 0 && (
                      <Space size={4}>
                        {item.tags.map((tag, index) => (
                          <Tag key={index} color="default">
                            {tag}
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
      </Space>

      {/* 编辑/新建弹窗 */}
      <Modal
        title={selectedItem ? '编辑知识项' : '新建知识项'}
        open={editModalVisible}
        onCancel={() => {
          setEditModalVisible(false)
          resetForm()
          setSelectedItem(null)
        }}
        onOk={selectedItem ? handleUpdate : handleCreate}
        width={700}
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <div style={{ marginBottom: 8 }}>标题</div>
            <Input
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              placeholder="请输入标题"
            />
          </div>
          <div>
            <div style={{ marginBottom: 8 }}>分类</div>
            <AutoComplete
              value={formData.category}
              onChange={(value) => setFormData({ ...formData, category: value })}
              options={categories.map(cat => ({ value: cat, label: cat }))}
              style={{ width: '100%' }}
              placeholder="选择或输入分类"
              filterOption={(inputValue, option) =>
                option.value.toLowerCase().includes(inputValue.toLowerCase())
              }
            />
          </div>
          <div>
            <div style={{ marginBottom: 8 }}>标签</div>
            <Select
              value={formData.tags}
              onChange={(value) => setFormData({ ...formData, tags: value })}
              style={{ width: '100%' }}
              mode="tags"
              placeholder="输入标签"
            />
          </div>
          <div>
            <div style={{ marginBottom: 8 }}>内容</div>
            <TextArea
              value={formData.content}
              onChange={(e) => setFormData({ ...formData, content: e.target.value })}
              rows={10}
              placeholder="请输入内容"
            />
          </div>
        </Space>
      </Modal>

      {/* 历史记录弹窗 */}
      <Modal
        title="版本历史"
        open={historyModalVisible}
        onCancel={() => {
          setHistoryModalVisible(false)
          setSelectedItem(null)
          setItemHistory([])
        }}
        footer={[
          <Button key="close" type="primary" onClick={() => {
            setHistoryModalVisible(false)
            setSelectedItem(null)
            setItemHistory([])
          }}>
            关闭
          </Button>
        ]}
        width={700}
      >
        <List
          dataSource={itemHistory}
          renderItem={(history, index) => (
            <List.Item>
              <List.Item.Meta
                title={
                  <Space>
                    <span>版本 {history.version}</span>
                    <Tag color="blue">{history.category}</Tag>
                  </Space>
                }
                description={
                  <Space direction="vertical" size="small">
                    <div style={{ maxHeight: 100, overflow: 'auto' }}>
                      {history.content}
                    </div>
                    <div style={{ fontSize: 12, color: '#999' }}>
                      更新者: {history.updated_by} | 
                      更新时间: {history.updated_at}
                    </div>
                  </Space>
                }
              />
            </List.Item>
          )}
        />
      </Modal>
    </Modal>
  )
}

export default KnowledgeManager
