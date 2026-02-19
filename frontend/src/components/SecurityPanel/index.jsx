import React, { useState, useEffect } from 'react'
import { Card, Statistic, Row, Col, Alert, List, Tag, Button, Space, Tabs, Modal, Form, Select, Switch } from 'antd'
import {
  SafetyOutlined,
  WarningOutlined,
  CheckCircleOutlined,
  LockOutlined,
  UnlockOutlined
} from '@ant-design/icons'
import axios from '../../axios_config'
import axiosNoAuth from 'axios'
import { useI18n } from '../../contexts/I18nContext'
import messageHelper from '../../utils/messageHelper'

// 创建不携带认证的 axios 实例
const publicApi = axiosNoAuth.create({
  baseURL: '/api'
})

const SecurityPanel = ({ visible, onClose, projectId }) => {
  const { t } = useI18n()
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState(null)
  const [events, setEvents] = useState([])
  const [accessControl, setAccessControl] = useState(null)
  const [accessModalVisible, setAccessModalVisible] = useState(false)
  const [twoFactorEnabled, setTwoFactorEnabled] = useState(false)
  const [form] = Form.useForm()

  const fetchSummary = async () => {
    try {
      const response = await publicApi.get('/security/summary')
      // 确保返回的数据包含所有需要的字段
      setSummary({
        total_events: response.data.total_events || 0,
        critical_count: response.data.critical_count || 0,
        high_count: response.data.high_count || 0,
        recent_alerts: response.data.recent_alerts || 0,
        affected_users: response.data.affected_users || 0,
        active_sessions: response.data.active_sessions || 1
      })
    } catch (error) {
      console.error('获取安全摘要失败:', error)
      // 使用默认数据
      setSummary({
        total_events: 0,
        critical_count: 0,
        high_count: 0,
        recent_alerts: 0,
        affected_users: 0,
        active_sessions: 1
      })
    }
  }

  const fetchEvents = async () => {
    try {
      const response = await publicApi.get('/security/audit')
      setEvents(response.data.events || [])
    } catch (error) {
      console.error('获取安全事件失败:', error)
      setEvents([])
    }
  }

  const fetchAccessControl = async () => {
    if (!projectId) return
    try {
      const response = await publicApi.get(`/security/access-control/${projectId}`)
      setAccessControl(response.data)
    } catch (error) {
      console.error('获取访问控制失败:', error)
    }
  }

  const handleSetAccessControl = async (values) => {
    try {
      await axios.post('/api/security/access-control', {
        project_id: projectId,
        access_level: values.access_level,
        allowed_users: values.allowed_users || []
      })
      messageHelper.success(t('securityCenter.accessControl'))
      setAccessModalVisible(false)
      fetchAccessControl()
    } catch (error) {
      console.error('设置访问控制失败:', error)
      messageHelper.error(t('securityCenter.accessControl'), error)
    }
  }

  const handleToggleTwoFactor = async () => {
    try {
      if (twoFactorEnabled) {
        await axios.delete('/api/security/two-factor')
        messageHelper.success(t('securityCenter.twoFactor') + ' ' + t('securityCenter.disabled'))
      } else {
        await axios.post('/api/security/two-factor')
        messageHelper.success(t('securityCenter.twoFactor') + ' ' + t('securityCenter.enabled'))
      }
      setTwoFactorEnabled(!twoFactorEnabled)
    } catch (error) {
      console.error('切换双因素认证失败:', error)
      messageHelper.error(t('message.operationFailed'), error)
    }
  }

  useEffect(() => {
    if (visible) {
      fetchSummary()
      fetchEvents()
      fetchAccessControl()
    }
  }, [visible, projectId])

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'red',
      high: 'orange',
      medium: 'gold',
      low: 'blue'
    }
    return colors[severity] || 'default'
  }

  if (!visible) return null

  return (
    <Card
      title={
        <Space>
          <SafetyOutlined />
          {t('securityCenter.title')}
          <Button
            type="text"
            size="small"
            onClick={() => onClose && onClose()}
            style={{ marginLeft: 'auto' }}
          >
            ×
          </Button>
        </Space>
      }
    >
      <Tabs
        defaultActiveKey="overview"
        items={[
          {
            key: 'overview',
            label: t('securityCenter.overview'),
            children: (
              <Space direction="vertical" style={{ width: '100%' }} size="large">
                {/* 安全统计 */}
                {summary && (
                  <Row gutter={[16, 16]}>
                    <Col span={6}>
                      <Card size="small">
                        <Statistic
                          title={t('securityCenter.totalEvents')}
                          value={summary.total_events}
                          prefix={<SafetyOutlined />}
                          valueStyle={{ color: summary.total_events > 0 ? '#cf1322' : '#3f8600' }}
                        />
                      </Card>
                    </Col>
                    <Col span={6}>
                      <Card size="small">
                        <Statistic
                          title={t('securityCenter.criticalEvents')}
                          value={summary.critical_count}
                          prefix={<WarningOutlined />}
                          valueStyle={{ color: '#cf1322' }}
                        />
                      </Card>
                    </Col>
                    <Col span={6}>
                      <Card size="small">
                        <Statistic
                          title={t('securityCenter.highRiskEvents')}
                          value={summary.high_count}
                          valueStyle={{ color: '#fa8c16' }}
                        />
                      </Card>
                    </Col>
                    <Col span={6}>
                      <Card size="small">
                        <Statistic
                          title={t('securityCenter.affectedUsers')}
                          value={summary.affected_users}
                        />
                      </Card>
                    </Col>
                  </Row>
                )}

                {/* 访问控制 */}
                <Card
                  title={
                    <Space>
                      <LockOutlined />
                      {t('securityCenter.accessControl')}
                    </Space>
                  }
                  extra={
                    <Button onClick={() => setAccessModalVisible(true)}>
                      {t('securityCenter.configure')}
                    </Button>
                  }
                  size="small"
                >
                  {accessControl ? (
                    <Space direction="vertical" style={{ width: '100%' }}>
                      <div>
                        <strong>{t('securityCenter.accessLevel')}:</strong>
                        <Tag color={accessControl.access_level === 'public' ? 'green' : 'red'}>
                          {accessControl.access_level === 'public' ? t('securityCenter.public') : t('securityCenter.private')}
                        </Tag>
                      </div>
                      {accessControl.access_level === 'private' && accessControl.allowed_users && (
                        <div>
                          <strong>{t('securityCenter.allowedUsers')}:</strong>
                          <div style={{ marginTop: 8 }}>
                            {accessControl.allowed_users.map(user => (
                              <Tag key={user}>{user}</Tag>
                            ))}
                          </div>
                        </div>
                      )}
                    </Space>
                  ) : (
                    <Alert
                      message={t('securityCenter.notConfigured')}
                      description={t('securityCenter.notConfiguredDesc')}
                      type="info"
                      showIcon
                    />
                  )}
                </Card>

                {/* 双因素认证 */}
                <Card
                  title={t('securityCenter.twoFactor')}
                  size="small"
                >
                  <Space>
                    <Switch
                      checked={twoFactorEnabled}
                      onChange={handleToggleTwoFactor}
                      checkedChildren={<CheckCircleOutlined />}
                      unCheckedChildren={<UnlockOutlined />}
                    />
                    <span>{twoFactorEnabled ? t('securityCenter.enabled') : t('securityCenter.disabled')}</span>
                  </Space>
                </Card>
              </Space>
            )
          },
          {
            key: 'events',
            label: t('securityCenter.events'),
            children: (
              <List
                dataSource={events}
                renderItem={event => (
                  <Alert
                    message={
                      <Space>
                        <Tag color={getSeverityColor(event.severity)}>
                          {event.severity}
                        </Tag>
                        <span>{event.event_type}</span>
                      </Space>
                    }
                    description={
                      <Space direction="vertical" style={{ width: '100%' }}>
                        <div>{event.description}</div>
                        <Space>
                          <span>{t('securityCenter.user')}: {event.user_id || t('securityCenter.system')}</span>
                          {event.ip_address && <span>{t('securityCenter.ip')}: {event.ip_address}</span>}
                          <span>{event.created_at}</span>
                        </Space>
                      </Space>
                    }
                    type={event.severity === 'critical' || event.severity === 'high' ? 'error' : 'info'}
                    showIcon
                    style={{ marginBottom: 8 }}
                  />
                )}
              />
            )
          }
        ]}
      />

      {/* 访问控制配置弹窗 */}
      <Modal
        title={t('securityCenter.configureAccess')}
        open={accessModalVisible}
        onCancel={() => setAccessModalVisible(false)}
        onOk={async () => {
          try {
            const values = await form.validateFields()
            await handleSetAccessControl(values)
          } catch (error) {
            console.error('表单验证失败:', error)
          }
        }}
      >
        <Form
          form={form}
          onFinish={handleSetAccessControl}
          initialValues={{
            access_level: accessControl?.access_level || 'public',
            allowed_users: accessControl?.allowed_users || []
          }}
        >
          <Form.Item
            name="access_level"
            label={t('securityCenter.accessLevel')}
            rules={[{ required: true, message: t('securityCenter.selectAccessLevel') }]}
          >
            <Select>
              <Select.Option value="public">{t('securityCenter.publicOption')}</Select.Option>
              <Select.Option value="private">{t('securityCenter.privateOption')}</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item
            noStyle
            shouldUpdate={(prevValues, currentValues) => 
              prevValues.access_level !== currentValues.access_level
            }
          >
            {({ getFieldValue }) => 
              getFieldValue('access_level') === 'private' ? (
                <Form.Item
                  name="allowed_users"
                  label={t('securityCenter.allowedUsers')}
                  rules={[{ required: true, message: t('securityCenter.selectUsers') }]}
                >
                  <Select mode="tags" placeholder={t('securityCenter.inputUsername')} />
                </Form.Item>
              ) : null
            }
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default SecurityPanel
