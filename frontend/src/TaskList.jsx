import { useState, useEffect } from 'react'
import {
  Table,
  Card,
  Tag,
  Button,
  Space,
  Statistic,
  Row,
  Col,
  Select,
  Tooltip,
  Input,
  Drawer,
  Popconfirm,
  Modal,
  Alert,
  Dropdown
} from 'antd'
import StatusTag from './components/StatusTag'
import messageHelper from './utils/messageHelper'
import {
  ReloadOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  CloseCircleOutlined,
  SyncOutlined,
  SearchOutlined,
  InfoCircleOutlined,
  DeleteOutlined,
  RedoOutlined,
  UndoOutlined,
  PlayCircleOutlined,
  ThunderboltOutlined,
  MoreOutlined
} from '@ant-design/icons'
import axios from 'axios'
import { useI18n } from './contexts/I18nContext'
import './TaskList.css'

const { Search } = Input
const { Option } = Select

const TaskList = () => {
  const { t } = useI18n()
  const [tasks, setTasks] = useState([])
  const [filteredTasks, setFilteredTasks] = useState([])
  const [loading, setLoading] = useState(false)
  const [statistics, setStatistics] = useState({
    total: 0,
    completed: 0,
    processing: 0,
    error: 0,
    pending: 0
  })
  const [filterStatus, setFilterStatus] = useState(null)
  const [searchText, setSearchText] = useState('')
  const [selectedTask, setSelectedTask] = useState(null)
  const [detailVisible, setDetailVisible] = useState(false)
  const [selectedRowKeys, setSelectedRowKeys] = useState([])
  const [deleteLoading, setDeleteLoading] = useState(false)
  const [retryLoading, setRetryLoading] = useState(false)
  const [retryModalVisible, setRetryModalVisible] = useState(false)
  const [retryTarget, setRetryTarget] = useState(null)
  const [retryProjectId, setRetryProjectId] = useState(null)
  const [projectLogs, setProjectLogs] = useState([])
  const [logsLoading, setLogsLoading] = useState(false)

  const fetchTasks = async () => {
    setLoading(true)
    try {
      // 同时获取项目和任务数据
      const [projectsResponse, tasksResponse] = await Promise.all([
        axios.get('/api/projects/'),
        axios.get('/api/tasks')
      ])

      const projectsData = projectsResponse.data
      const tasksData = tasksResponse.data

      // 按项目分组任务
      const groupedTasks = {}
      tasksData.forEach(task => {
        if (!groupedTasks[task.project_id]) {
          groupedTasks[task.project_id] = {
            project_id: task.project_id,
            tasks: [],
            created_at: task.created_at
          }
        }
        groupedTasks[task.project_id].tasks.push(task)
      })

      // 合并项目和任务数据
      const mergedProjects = {}

      // 先添加所有项目
      projectsData.forEach(project => {
        mergedProjects[project.project_id] = {
          project_id: project.project_id,
          requirement: project.requirement,
          tech_stack: project.tech_stack,
          status: project.status,
          created_at: project.created_at,
          completed_at: project.completed_at,
          output_path: project.output_path,
          tasks: groupedTasks[project.project_id]?.tasks || [],
          agents: project.agents || [],
          artifacts: project.artifacts || {}
        }
      })

      // 转换为数组并按创建时间排序
      const projects = Object.values(mergedProjects)
        .map(project => ({
          ...project,
          task_count: project.tasks.length,
          completed_count: project.tasks.filter(task => task.status === 'completed').length,
          error_count: project.tasks.filter(task => task.status === 'error').length,
          working_count: project.tasks.filter(task => task.status === 'working').length,
          pending_count: project.tasks.filter(task => task.status === 'pending').length,
          overall_progress: project.tasks.length > 0
            ? project.tasks.reduce((sum, task) => sum + (task.progress || 0), 0) / project.tasks.length
            : 0,
          overall_status: getProjectOverallStatus(project.tasks)
        }))
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))

      setTasks(projects)
      applyFilters(projects)
      // 使用已获取的数据，避免重复请求
      fetchStatistics(projectsData, tasksData)
    } catch (error) {
      messageHelper.error(t('taskList.messages.fetchFailed'), error)
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  const getProjectOverallStatus = (tasks) => {
    if (tasks.some(task => task.status === 'error')) return 'error'
    if (tasks.some(task => task.status === 'working')) return 'working'
    if (tasks.every(task => task.status === 'completed')) return 'completed'
    return 'pending'
  }

  const fetchStatistics = async (projectsData = null, tasksData = null) => {
    try {
      let projectsDataToUse, tasksDataToUse

      // 如果传入了数据，直接使用；否则重新请求
      if (projectsData && tasksData) {
        projectsDataToUse = projectsData
        tasksDataToUse = tasksData
      } else {
        // 同时获取项目和任务数据
        const [projectsResponse, tasksResponse] = await Promise.all([
          axios.get('/api/projects/'),
          axios.get('/api/tasks')
        ])
        projectsDataToUse = projectsResponse.data
        tasksDataToUse = tasksResponse.data
      }

      // 按项目分组任务
      const projectTasks = {}
      tasksDataToUse.forEach(task => {
        if (!projectTasks[task.project_id]) {
          projectTasks[task.project_id] = {
            tasks: []
          }
        }
        projectTasks[task.project_id].tasks.push(task)
      })

      // 计算每个项目的整体状态
      const projectStatuses = {}
      projectsDataToUse.forEach(project => {
        const tasks = projectTasks[project.project_id]?.tasks || []
        let overallStatus

        if (tasks.length === 0) {
          // 如果没有任务，使用项目的状态
          overallStatus = project.status
        } else {
          // 如果有任务，根据任务状态计算整体状态
          if (tasks.some(t => t.status === 'error')) {
            overallStatus = 'error'
          } else if (tasks.some(t => t.status === 'working')) {
            overallStatus = 'working'
          } else if (tasks.every(t => t.status === 'completed')) {
            overallStatus = 'completed'
          } else {
            overallStatus = 'pending'
          }
        }

        projectStatuses[project.project_id] = overallStatus
      })

      const projectList = Object.values(projectsDataToUse)

      setStatistics({
        total: projectList.length,
        completed: projectList.filter(p => projectStatuses[p.project_id] === 'completed').length,
        processing: projectList.filter(p => projectStatuses[p.project_id] === 'working').length,
        error: projectList.filter(p => projectStatuses[p.project_id] === 'error').length,
        pending: projectList.filter(p => projectStatuses[p.project_id] === 'pending').length
      })
    } catch (error) {
      console.error('获取统计信息失败:', error)
    }
  }

  const applyFilters = (taskData = tasks) => {
    let filtered = taskData

    // 状态过滤（使用项目的整体状态）
    if (filterStatus) {
      filtered = filtered.filter(task => task.overall_status === filterStatus)
    }

    // 搜索过滤（使用项目级别的字段）
    if (searchText) {
      filtered = filtered.filter(task =>
        task.project_id.toLowerCase().includes(searchText.toLowerCase()) ||
        (task.requirement && task.requirement.toLowerCase().includes(searchText.toLowerCase())) ||
        (task.tech_stack && task.tech_stack.toLowerCase().includes(searchText.toLowerCase()))
      )
    }

    setFilteredTasks(filtered)
  }

  useEffect(() => {
    fetchTasks()
    // 每10秒自动刷新一次（项目执行期间需要更频繁的更新）
    const interval = setInterval(fetchTasks, 10000)
    return () => clearInterval(interval)
  }, []) // 空依赖数组表示仅在组件挂载时执行一次

  // 监听全局刷新事件
  useEffect(() => {
    const handleTaskRefresh = () => {
      console.log('[TaskList] 收到刷新事件')
      fetchTasks()
    }

    window.addEventListener('task-refresh', handleTaskRefresh)
    return () => {
      window.removeEventListener('task-refresh', handleTaskRefresh)
    }
  }, [])

  useEffect(() => {
    applyFilters()
  }, [filterStatus, searchText])

  const getStatusTag = (status) => {
    return <StatusTag status={status} />
  }

  const getProgressPercent = (progress) => {
    return Math.round(progress * 100)
  }

  const showTaskDetail = (task) => {
    // 如果项目正在进行中（working 或 pending 状态），跳转到项目开发页面
    if (task.overall_status === 'working' || task.overall_status === 'pending') {
      window.dispatchEvent(new CustomEvent('switch-to-project', {
        detail: { projectId: task.project_id }
      }))
    } else {
      // 已完成或错误的项目，显示详情抽屉
      setSelectedTask(task)
      setDetailVisible(true)
      fetchProjectLogs(task.project_id)
    }
  }

  const fetchProjectLogs = async (projectId) => {
    setLogsLoading(true)
    try {
      const response = await axios.get(`/api/projects/${projectId}/logs?limit=50`)
      setProjectLogs(response.data || [])
    } catch (error) {
      console.error('获取项目日志失败:', error)
      setProjectLogs([])
    } finally {
      setLogsLoading(false)
    }
  }

  const handleDeleteProject = async (projectId) => {
    try {
      await axios.delete(`/api/projects/${projectId}`)
      messageHelper.success(t('taskList.messages.projectDeleted'))
      fetchTasks()
    } catch (error) {
      messageHelper.error(t('taskList.messages.deleteProjectFailed'), error)
    }
  }

  const handleRetryProjectWithMode = async (projectId, mode) => {
    const project = tasks.find(p => p.project_id === projectId)
    if (!project || project.tasks.length === 0) {
      messageHelper.warning(t('taskList.messages.noTasks'))
      return
    }
    const taskIds = project.tasks.map(task => task.id)
    const modeText = {
      full: t('taskList.messages.retryMode.full'),
      continue: t('taskList.messages.retryMode.continue'),
      smart: t('taskList.messages.retryMode.smart')
    }

    const response = await axios.post('/api/tasks/retry', {
      task_ids: taskIds,
      mode: mode
    })

    messageHelper.success(t('taskList.messages.retrySuccess', { mode: modeText[mode], count: response.data.count }))
    messageHelper.info(t('taskList.messages.tasksStarted'))

    fetchTasks()

    // 切换到项目开发页面并设置项目ID
    window.dispatchEvent(new CustomEvent('switch-to-project', { detail: { projectId } }))
  }

  const handleBatchRetryWithMode = async (mode) => {
    const modeText = {
      full: t('taskList.messages.retryMode.full'),
      continue: t('taskList.messages.retryMode.continue'),
      smart: t('taskList.messages.retryMode.smart')
    }

    let allTaskIds = []
    let targetProjectId = null
    selectedRowKeys.forEach(projectId => {
      const project = tasks.find(p => p.project_id === projectId)
      if (project && project.tasks) {
        allTaskIds = [...allTaskIds, ...project.tasks.map(task => task.id)]
        if (!targetProjectId) {
          targetProjectId = projectId
        }
      }
    })

    const response = await axios.post('/api/tasks/retry', {
      task_ids: allTaskIds,
      mode: mode
    })

    messageHelper.success(t('taskList.messages.retrySuccess', { mode: modeText[mode], count: response.data.count }))
    messageHelper.info(t('taskList.messages.tasksStarted'))

    setSelectedRowKeys([])
    fetchTasks()

    // 切换到项目开发页面并设置项目ID
    if (targetProjectId) {
      window.dispatchEvent(new CustomEvent('switch-to-project', { detail: { projectId: targetProjectId } }))
    }
  }

  const handleRetryTask = async (taskId, mode = 'continue') => {
    const modeText = {
      full: t('taskList.messages.retryMode.full'),
      continue: t('taskList.messages.retryMode.continue'),
      smart: t('taskList.messages.retryMode.smart')
    }

    try {
      // 找到该任务所属的项目
      let targetProjectId = null
      for (const project of tasks) {
        if (project.tasks.some(task => task.id === taskId)) {
          targetProjectId = project.project_id
          break
        }
      }

      const response = await axios.post('/api/tasks/retry', {
        task_ids: [taskId],
        mode: mode
      })

      messageHelper.success(t('taskList.messages.retrySuccess', { mode: modeText[mode], count: response.data.count }))
      messageHelper.info(t('taskList.messages.tasksStarted'))

      fetchTasks()

      // 切换到项目开发页面并设置项目ID
      if (targetProjectId) {
        window.dispatchEvent(new CustomEvent('switch-to-project', { detail: { projectId: targetProjectId } }))
      }
    } catch (error) {
      messageHelper.error(t('taskList.messages.retryFailed'), error)
    }
  }

  const handleDeleteTask = async (taskId) => {
    Modal.confirm({
      title: t('taskList.messages.deleteTaskTitle'),
      content: t('taskList.messages.deleteTaskConfirm'),
      okText: t('common.confirm'),
      cancelText: t('common.cancel'),
      onOk: async () => {
        try {
          await axios.delete(`/api/tasks/${taskId}`)
          messageHelper.success(t('taskList.messages.taskDeleted'))
          fetchTasks()
        } catch (error) {
          messageHelper.error(t('taskList.messages.deleteTaskFailed'), error)
        }
      }
    })
  }

  const openRetryModal = (type, projectId = null) => {
    setRetryTarget(type)
    setRetryProjectId(projectId)
    setRetryModalVisible(true)
  }

  const handleBatchDelete = async () => {
    if (selectedRowKeys.length === 0) {
      messageHelper.warning(t('taskList.messages.pleaseSelectProjects'))
      return
    }
    Modal.confirm({
      title: t('taskList.messages.batchDeleteTitle'),
      content: t('taskList.messages.batchDeleteConfirm', { count: selectedRowKeys.length }),
      okText: t('common.confirm'),
      cancelText: t('common.cancel'),
      onOk: async () => {
        setDeleteLoading(true)
        try {
          const response = await axios.delete('/api/projects/', {
            data: { project_ids: selectedRowKeys }
          })
          messageHelper.success(t('taskList.messages.batchDeleteSuccess', { count: response.data.count }))
          setSelectedRowKeys([])
          fetchTasks()
        } catch (error) {
          messageHelper.error(t('taskList.messages.batchDeleteFailed'), error)
        } finally {
          setDeleteLoading(false)
        }
      }
    })
  }

  const handleBatchRetry = async () => {
    if (selectedRowKeys.length === 0) {
      messageHelper.warning(t('taskList.messages.pleaseSelectProjectsToRetry'))
      return
    }
    openRetryModal('batch')
  }

  const columns = [
    {
      title: t('taskList.columns.projectId'),
      dataIndex: 'project_id',
      key: 'project_id',
      width: 180,
      render: (text) => (
        <Tooltip title={text}>
          <span style={{ cursor: 'pointer', fontWeight: 500 }}>{text}</span>
        </Tooltip>
      )
    },
    {
      title: t('taskList.columns.taskStats'),
      key: 'task_stats',
      width: 200,
      render: (_, record) => (
        <Space size="small" wrap>
          <Tag color="blue">{t('taskList.stats.total')}: {record.task_count}</Tag>
          <Tag color="success">{t('taskList.stats.completed')}: {record.completed_count}</Tag>
          <Tag color="processing">{t('taskList.stats.working')}: {record.working_count}</Tag>
          <Tag color="error">{t('taskList.stats.error')}: {record.error_count}</Tag>
          <Tag color="default">{t('taskList.stats.pending')}: {record.pending_count}</Tag>
        </Space>
      )
    },
    {
      title: t('taskList.columns.overallProgress'),
      dataIndex: 'overall_progress',
      key: 'overall_progress',
      width: 150,
      render: (progress, record) => (
        <div>
          <div style={{ marginBottom: 4 }}>
            <span style={{ fontSize: '12px' }}>{getProgressPercent(progress)}%</span>
          </div>
          <div
            style={{
              width: '100%',
              height: 6,
              backgroundColor: '#f0f0f0',
              borderRadius: 3,
              overflow: 'hidden'
            }}
          >
            <div
              style={{
                width: `${getProgressPercent(progress)}%`,
                height: '100%',
                backgroundColor: record.overall_status === 'error' ? '#ff4d4f' : '#1890ff',
                transition: 'width 0.3s ease'
              }}
            />
          </div>
        </div>
      )
    },
    {
      title: t('taskList.columns.overallStatus'),
      dataIndex: 'overall_status',
      key: 'overall_status',
      width: 100,
      render: (status) => getStatusTag(status),
      filters: [
        { text: t('taskList.status.pending'), value: 'pending' },
        { text: t('taskList.status.working'), value: 'working' },
        { text: t('taskList.status.completed'), value: 'completed' },
        { text: t('taskList.status.error'), value: 'error' }
      ]
    },
    {
      title: t('taskList.columns.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (date) => {
        const d = new Date(date)
        return (
          <div>
            <div>{d.toLocaleDateString('zh-CN')}</div>
            <div style={{ fontSize: '12px', color: '#888' }}>{d.toLocaleTimeString('zh-CN')}</div>
          </div>
        )
      },
      sorter: (a, b) => new Date(a.created_at) - new Date(b.created_at)
    },
    {
      title: t('taskList.columns.actions'),
      key: 'action',
      width: 150,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button
            type="link"
            size="small"
            icon={<InfoCircleOutlined />}
            onClick={() => showTaskDetail(record)}
          >
            {t('taskList.buttons.details')}
          </Button>
          <Popconfirm
            title={t('common.confirmDelete')}
            description={t('taskList.messages.deleteProjectConfirm', { projectId: record.project_id })}
            onConfirm={() => handleDeleteProject(record.project_id)}
            okText={t('common.confirm')}
            cancelText={t('common.cancel')}
          >
            <Button
              type="link"
              size="small"
              danger
              icon={<DeleteOutlined />}
            >
              {t('taskList.buttons.delete')}
            </Button>
          </Popconfirm>
        </Space>
      )
    }
  ]

  return (
    <div className="task-list-container">
      <Card
        title={
          <Space>
            <SyncOutlined />
            <span>{t('taskList.title')}</span>
          </Space>
        }
        extra={
          <Space>
            {selectedRowKeys.length > 0 && (
              <Dropdown
                menu={{
                  items: [
                    {
                      key: 'retry-continue',
                      icon: <PlayCircleOutlined />,
                      label: t('taskList.buttons.continue', { count: selectedRowKeys.length }),
                      onClick: () => handleBatchRetryWithMode('continue')
                    },
                    {
                      key: 'retry-smart',
                      icon: <ThunderboltOutlined />,
                      label: t('taskList.buttons.smartRetry', { count: selectedRowKeys.length }),
                      onClick: () => handleBatchRetryWithMode('smart')
                    },
                    {
                      key: 'retry-full',
                      icon: <UndoOutlined />,
                      label: t('taskList.buttons.startFromBeginning', { count: selectedRowKeys.length }),
                      onClick: () => handleBatchRetryWithMode('full')
                    },
                    { type: 'divider' },
                    {
                      key: 'delete',
                      icon: <DeleteOutlined />,
                      label: t('taskList.buttons.delete', { count: selectedRowKeys.length }),
                      danger: true,
                      onClick: handleBatchDelete
                    }
                  ]
                }}
                trigger={['click']}
                placement="bottomRight"
              >
                <Button
                  icon={<MoreOutlined />}
                  loading={retryLoading || deleteLoading}
                >
                  {t('taskList.buttons.batchOperations', { count: selectedRowKeys.length })}
                </Button>
              </Dropdown>
            )}
            <Button
              type="primary"
              icon={<ReloadOutlined />}
              onClick={fetchTasks}
              loading={loading}
            >
              {t('taskList.buttons.refresh')}
            </Button>
          </Space>
        }
      >
        {/* 统计信息 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={4}>
            <Statistic title={t('taskList.stats.total')} value={statistics.total} />
          </Col>
          <Col span={4}>
            <Statistic
              title={t('taskList.stats.completed')}
              value={statistics.completed}
              valueStyle={{ color: '#52c41a' }}
            />
          </Col>
          <Col span={4}>
            <Statistic
              title={t('taskList.stats.working')}
              value={statistics.processing}
              valueStyle={{ color: '#1890ff' }}
            />
          </Col>
          <Col span={4}>
            <Statistic
              title={t('taskList.stats.pending')}
              value={statistics.pending}
              valueStyle={{ color: '#8c8c8c' }}
            />
          </Col>
          <Col span={4}>
            <Statistic
              title={t('taskList.stats.error')}
              value={statistics.error}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Col>
          <Col span={4}>
            <Statistic
              title={t('taskList.stats.completionRate')}
              value={statistics.total > 0 ? Math.round((statistics.completed / statistics.total) * 100) : 0}
              suffix="%"
            />
          </Col>
        </Row>

        {/* 过滤和搜索 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={12}>
            <Search
              placeholder={t('taskList.search.placeholder')}
              allowClear
              enterButton={<SearchOutlined />}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              onSearch={() => applyFilters()}
            />
          </Col>
          <Col span={12}>
            <Select
              style={{ width: '100%' }}
              placeholder={t('taskList.filter.placeholder')}
              allowClear
              value={filterStatus}
              onChange={(value) => setFilterStatus(value)}
            >
              <Option value="pending">{t('taskList.status.pending')}</Option>
              <Option value="working">{t('taskList.status.working')}</Option>
              <Option value="completed">{t('taskList.status.completed')}</Option>
              <Option value="error">{t('taskList.status.error')}</Option>
            </Select>
          </Col>
        </Row>

        {/* 任务表格 */}
        <Table
          columns={columns}
          dataSource={filteredTasks}
          rowKey="project_id"
          loading={loading}
          scroll={{ x: 1200 }}
          pagination={{
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => t('taskList.pagination.total', { total }),
            pageSizeOptions: ['10', '20', '50', '100']
          }}
          onRow={(record) => ({
            onDoubleClick: () => showTaskDetail(record)
          })}
          rowSelection={{
            selectedRowKeys,
            onChange: (newSelectedRowKeys) => setSelectedRowKeys(newSelectedRowKeys),
          }}
        />
      </Card>

      {/* 任务详情抽屉 */}
      <Drawer
        title={
          <Space style={{ width: '100%', justifyContent: 'space-between' }}>
            <Space>
              <InfoCircleOutlined />
              <span>{t('taskList.detail.title')}</span>
            </Space>
            <Dropdown
              menu={{
                items: [
                  {
                    key: 'regenerate',
                    icon: <ReloadOutlined />,
                    label: t('taskList.buttons.regenerate'),
                    onClick: () => handleRetryProjectWithMode(selectedTask?.project_id, 'basic')
                  }
                ]
              }}
              trigger={['click']}
              placement="bottomRight"
            >
              <Button
                type="text"
                icon={<MoreOutlined />}
                size="small"
                style={{ padding: 0 }}
              />
            </Dropdown>
          </Space>
        }
        width={800}
        open={detailVisible}
        onClose={() => setDetailVisible(false)}
      >
        {selectedTask && (
          <div className="task-detail">
            <Card size="small" style={{ marginBottom: 16 }}>
              <div style={{ marginBottom: 12 }}>
                <strong>{t('taskList.detail.projectId')}:</strong> {selectedTask.project_id}
              </div>
              <div style={{ marginBottom: 12 }}>
                <strong>{t('taskList.detail.overallStatus')}:</strong> {getStatusTag(selectedTask.overall_status)}
              </div>
              <div style={{ marginBottom: 12 }}>
                <strong>{t('taskList.detail.overallProgress')}:</strong> {getProgressPercent(selectedTask.overall_progress)}%
              </div>
              <div style={{ marginBottom: 12 }}>
                <strong>{t('taskList.detail.taskStats')}:</strong>
                <Space size="small" style={{ marginLeft: 8 }}>
                  <Tag color="blue">{t('taskList.stats.total')}: {selectedTask.task_count}</Tag>
                  <Tag color="success">{t('taskList.stats.completed')}: {selectedTask.completed_count}</Tag>
                  <Tag color="processing">{t('taskList.stats.working')}: {selectedTask.working_count}</Tag>
                  <Tag color="error">{t('taskList.stats.error')}: {selectedTask.error_count}</Tag>
                  <Tag color="default">{t('taskList.stats.pending')}: {selectedTask.pending_count}</Tag>
                </Space>
              </div>
              <div style={{ marginBottom: 12 }}>
                <strong>{t('taskList.detail.createdAt')}:</strong> {new Date(selectedTask.created_at).toLocaleString('zh-CN')}
              </div>
            </Card>

            <Card size="small" title={t('taskList.detail.taskList')} style={{ marginBottom: 16 }}>
              <Space direction="vertical" style={{ width: '100%' }} size="small">
                {selectedTask.tasks.map(task => (
                  <Card key={task.id} size="small" style={{ backgroundColor: '#fafafa' }}>
                    <Row justify="space-between" align="middle">
                      <Col>
                        <Space>
                          <strong>{task.agent_name}</strong>
                          <Tag color="blue" style={{ fontSize: 11 }}>{task.agent_role}</Tag>
                          {getStatusTag(task.status)}
                        </Space>
                      </Col>
                      <Col>
                        <span style={{ fontSize: '12px' }}>{getProgressPercent(task.progress)}%</span>
                      </Col>
                    </Row>
                    <div style={{ marginTop: 8, fontSize: '13px', color: '#666' }}>
                      {t('taskList.detail.currentTask')}: {task.current_task || t('taskList.detail.none')}
                    </div>
                    <Row gutter={16} style={{ marginTop: 8 }}>
                      <Col span={12}>
                        <span style={{ fontSize: '12px', color: '#999' }}>
                          {t('taskList.detail.createdAt')}: {new Date(task.created_at).toLocaleString('zh-CN')}
                        </span>
                      </Col>
                      <Col span={12} style={{ textAlign: 'right' }}>
                        <Dropdown
                          menu={{
                            items: [
                              {
                                key: 'regenerate',
                                icon: <ReloadOutlined />,
                                label: t('taskList.buttons.regenerate'),
                                onClick: () => handleRetryTask(task.id, 'basic')
                              },
                              { type: 'divider' },
                              {
                                key: 'delete',
                                icon: <DeleteOutlined />,
                                label: t('taskList.buttons.delete'),
                                danger: true,
                                onClick: () => handleDeleteTask(task.id)
                              }
                            ]
                          }}
                          trigger={['click']}
                          placement="bottomRight"
                        >
                          <Button
                            type="text"
                            icon={<MoreOutlined />}
                            size="small"
                            style={{ padding: 0 }}
                          />
                        </Dropdown>
                      </Col>
                    </Row>
                    {task.error_message && (
                      <div style={{ marginTop: 8, color: '#ff4d4f', fontSize: '12px' }}>
                        {t('taskList.detail.error')}: {task.error_message}
                      </div>
                    )}
                  </Card>
                ))}
              </Space>
            </Card>
          </div>
        )}
      </Drawer>
    </div>
  )
}

export default TaskList
