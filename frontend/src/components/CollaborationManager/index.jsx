import React, { useState, useEffect } from 'react'
import { Card, List, Button, Space, Tag, Modal, Empty, Select, Checkbox, Popconfirm } from 'antd'
import { TeamOutlined, ShareAltOutlined, UserDeleteOutlined, PlusOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import messageHelper from '../../utils/messageHelper'

const { Option } = Select

const CollaborationManager = ({ projectId: propProjectId, visible, onClose }) => {
  const [loading, setLoading] = useState(false)
  const [collaborators, setCollaborators] = useState([])
  const [sharedResources, setSharedResources] = useState([])
  const [projects, setProjects] = useState([])
  const [selectedProjectId, setSelectedProjectId] = useState(propProjectId || null)
  const [addCollabModalVisible, setAddCollabModalVisible] = useState(false)
  const [shareModalVisible, setShareModalVisible] = useState(false)

  const [selectedUsers, setSelectedUsers] = useState([])
  const [selectedPermissions, setSelectedPermissions] = useState(['read'])
  const [selectedTargetProjects, setSelectedTargetProjects] = useState([])
  const [shareType, setShareType] = useState('knowledge')

  const fetchCollaborators = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      setCollaborators([])
      return
    }
    setLoading(true)
    try {
      const response = await axios.get(`/api/collaboration/collaborators/${pid}`)
      setCollaborators(response.data.collaborators || [])
    } catch (error) {
      console.error('获取协作者失败:', error)
      messageHelper.error('获取协作者失败', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchSharedResources = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      setSharedResources([])
      return
    }
    setLoading(true)
    try {
      const response = await axios.get(`/api/collaboration/shared/${pid}`)
      setSharedResources(response.data.resources || [])
    } catch (error) {
      console.error('获取共享资源失败:', error)
      messageHelper.error('获取共享资源失败', error)
    } finally {
      setLoading(false)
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

  const handleAddCollaborators = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      messageHelper.warning('请先选择项目')
      return
    }
    if (selectedUsers.length === 0) {
      messageHelper.warning('请选择用户')
      return
    }
    try {
      await axios.post('/api/collaboration/collaborators', {
        project_id: pid,
        collaborator_ids: selectedUsers,
        permissions: selectedPermissions
      })
      messageHelper.success('添加成功')
      setAddCollabModalVisible(false)
      setSelectedUsers([])
      setSelectedPermissions(['read'])
      fetchCollaborators()
    } catch (error) {
      console.error('添加失败:', error)
      messageHelper.error('添加失败', error)
    }
  }

  const handleRemoveCollaborator = async (userId) => {
    const pid = selectedProjectId || propProjectId
    if (!pid) return
    try {
      await axios.delete(`/api/collaboration/collaborators/${pid}/${userId}`)
      messageHelper.success('移除成功')
      fetchCollaborators()
    } catch (error) {
      console.error('移除失败:', error)
      messageHelper.error('移除失败', error)
    }
  }

  const handleShareResources = async () => {
    const pid = selectedProjectId || propProjectId
    if (!pid) {
      messageHelper.warning('请先选择项目')
      return
    }
    if (selectedTargetProjects.length === 0) {
      messageHelper.warning('请选择目标项目')
      return
    }
    try {
      await axios.post('/api/collaboration/share', {
        project_id: pid,
        target_project_ids: selectedTargetProjects,
        share_type: shareType
      })
      messageHelper.success('分享成功')
      setShareModalVisible(false)
      setSelectedTargetProjects([])
      fetchSharedResources()
    } catch (error) {
      console.error('分享失败:', error)
      messageHelper.error('分享失败', error)
    }
  }

  useEffect(() => {
    if (visible) {
      fetchProjects()
      if (!propProjectId && projects.length > 0) {
        setSelectedProjectId(projects[0].project_id)
      }
      fetchCollaborators()
      fetchSharedResources()
    }
  }, [visible, selectedProjectId, propProjectId])

  return (
    <Modal
      title={
        <Space>
          <TeamOutlined />
          项目协作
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

        {/* 协作者管理 */}
        <Card
          title="协作者"
          extra={
            <Button
              icon={<PlusOutlined />}
              onClick={() => setAddCollabModalVisible(true)}
            >
              添加协作者
            </Button>
          }
          size="small"
        >
          <List
            loading={loading}
            dataSource={collaborators}
            renderItem={collab => (
              <List.Item
                actions={[
                  <Popconfirm
                    title="确认移除"
                    description="确定要移除该协作者吗？"
                    onConfirm={() => handleRemoveCollaborator(collab.user_id)}
                    okText="确定"
                    cancelText="取消"
                  >
                    <Button
                      type="link"
                      danger
                      icon={<UserDeleteOutlined />}
                    >
                      移除
                    </Button>
                  </Popconfirm>
                ]}
              >
                <List.Item.Meta
                  title={collab.user_id}
                  description={
                    <Space>
                      {collab.permissions?.map(perm => (
                        <Tag key={perm} color={perm === 'read' ? 'blue' : perm === 'write' ? 'green' : 'red'}>
                          {perm}
                        </Tag>
                      ))}
                    </Space>
                  }
                />
              </List.Item>
            )}
          />
        </Card>

        {/* 资源分享 */}
        <Card
          title="共享资源"
          extra={
            <Button
              icon={<ShareAltOutlined />}
              onClick={() => setShareModalVisible(true)}
            >
              分享资源
            </Button>
          }
          size="small"
        >
          <List
            loading={loading}
            dataSource={sharedResources}
            renderItem={resource => (
              <List.Item>
                <List.Item.Meta
                  title={
                    <Space>
                      <span>{resource.resource_title}</span>
                      <Tag color={resource.resource_type === 'knowledge' ? 'blue' : 'green'}>
                        {resource.resource_type}
                      </Tag>
                    </Space>
                  }
                  description={
                    <Space>
                      <span>来源: {resource.source_project_id}</span>
                      <span>分享者: {resource.shared_by}</span>
                    </Space>
                  }
                />
              </List.Item>
            )}
          />
        </Card>
      </Space>

      {/* 添加协作者弹窗 */}
      <Modal
        title="添加协作者"
        open={addCollabModalVisible}
        onCancel={() => {
          setAddCollabModalVisible(false)
          setSelectedUsers([])
          setSelectedPermissions(['read'])
        }}
        onOk={handleAddCollaborators}
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <div style={{ marginBottom: 8 }}>选择用户</div>
            <Select
              mode="multiple"
              value={selectedUsers}
              onChange={setSelectedUsers}
              style={{ width: '100%' }}
              placeholder="选择要添加的用户"
            >
              <Option value="user1">User 1</Option>
              <Option value="user2">User 2</Option>
              <Option value="user3">User 3</Option>
            </Select>
          </div>
          <div>
            <div style={{ marginBottom: 8 }}>权限</div>
            <Checkbox.Group
              value={selectedPermissions}
              onChange={setSelectedPermissions}
            >
              <Space direction="vertical">
                <Checkbox value="read">读取</Checkbox>
                <Checkbox value="write">写入</Checkbox>
                <Checkbox value="delete">删除</Checkbox>
              </Space>
            </Checkbox.Group>
          </div>
        </Space>
      </Modal>

      {/* 分享资源弹窗 */}
      <Modal
        title="分享资源"
        open={shareModalVisible}
        onCancel={() => {
          setShareModalVisible(false)
          setSelectedTargetProjects([])
          setShareType('knowledge')
        }}
        onOk={handleShareResources}
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <div style={{ marginBottom: 8 }}>选择目标项目</div>
            <Select
              mode="multiple"
              value={selectedTargetProjects}
              onChange={setSelectedTargetProjects}
              style={{ width: '100%' }}
              placeholder="选择要分享的项目"
            >
              {projects
                .filter(p => p.project_id !== projectId)
                .map(project => (
                  <Option key={project.project_id} value={project.project_id}>
                    {project.project_id}
                  </Option>
                ))}
            </Select>
          </div>
          <div>
            <div style={{ marginBottom: 8 }}>分享类型</div>
            <Select
              value={shareType}
              onChange={setShareType}
              style={{ width: '100%' }}
            >
              <Option value="knowledge">知识库</Option>
              <Option value="memory">记忆</Option>
              <Option value="all">全部</Option>
            </Select>
          </div>
        </Space>
      </Modal>
    </Modal>
  )
}

export default CollaborationManager
