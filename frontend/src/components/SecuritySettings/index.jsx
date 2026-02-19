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
import IPFilterManager from '../IPFilterManager'
import axiosNoAuth from 'axios'
import { useI18n } from '../../contexts/I18nContext'
import messageHelper from '../../utils/messageHelper'

// 创建不携带认证的 axios 实例
const publicApi = axiosNoAuth.create({
  baseURL: '/api'
})

const SecuritySettings = ({ projectId }) => {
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
      console.error(t('securitySettings.messages.fetchSummaryFailed'), ':', error)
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
      console.error(t('securitySettings.messages.fetchEventsFailed'), ':', error)
      setEvents([])
    }
  }

  const fetchAccessControl = async () => {
    if (!projectId) return
    try {
      const response = await publicApi.get(`/security/access-control/${projectId}`)
      setAccessControl(response.data)
    } catch (error) {
      console.error(t('securitySettings.messages.fetchAccessControlFailed'), ':', error)
    }
  }

  const handleSetAccessControl = async (values) => {
    try {
      const payload = {
        access_level: values.access_level,
        allowed_users: values.allowed_users || []
      }
      if (projectId) {
        payload.project_id = projectId
      }
      await axios.post('/api/security/access-control', payload)
      messageHelper.success(t('securitySettings.messages.accessControlUpdated'))
      setAccessModalVisible(false)
      fetchAccessControl()
    } catch (error) {
      console.error(t('securitySettings.messages.setAccessControlFailed'), ':', error)
      messageHelper.error(t('securitySettings.messages.setAccessControlFailed'), error)
    }
  }

  const handleToggleTwoFactor = async () => {
    try {
      if (twoFactorEnabled) {
        await axios.delete('/api/security/two-factor')
        messageHelper.success(t('securitySettings.messages.twoFactorDisabled'))
      } else {
        await axios.post('/api/security/two-factor')
        messageHelper.success(t('securitySettings.messages.twoFactorEnabled'))
      }
      setTwoFactorEnabled(!twoFactorEnabled)
    } catch (error) {
      console.error(t('securitySettings.messages.toggleTwoFactorFailed'), ':', error)
      messageHelper.error(t('securitySettings.messages.toggleTwoFactorFailed'), error)
    }
  }

  useEffect(() => {
    fetchSummary()
    fetchEvents()
    fetchAccessControl()
  }, [projectId])

  const getSeverityColor = (severity) => {
    const colors = {
      critical: 'red',
      high: 'orange',
      medium: 'gold',
      low: 'blue'
    }
    return colors[severity] || 'default'
  }

  return (
    <Space direction="vertical" style={{ width: '100%' }} size="large">
      {/* IP 白名单/黑名单管理 */}
      <IPFilterManager />

      {/* 安全统计 */}
      <Card size="small" title={t('securitySettings.overview')}>
        <Row gutter={[16, 16]}>
          <Col span={6}>
            <Statistic
              title={t('securitySettings.totalEvents')}
              value={summary?.total_events || 0}
              prefix={<SafetyOutlined />}
              valueStyle={{ color: (summary?.total_events || 0) > 0 ? '#cf1322' : '#3f8600' }}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title={t('securitySettings.criticalEvents')}
              value={summary?.critical_count || 0}
              prefix={<WarningOutlined />}
              valueStyle={{ color: '#cf1322' }}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title={t('securitySettings.highRiskEvents')}
              value={summary?.high_count || 0}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title={t('securitySettings.affectedUsers')}
              value={summary?.affected_users || 0}
            />
          </Col>
        </Row>
      </Card>

      {/* 安全事件列表 */}
      <Card size="small" title={t('securitySettings.events')}>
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
                    <span>{t('securitySettings.user')}: {event.user_id || t('securitySettings.system')}</span>
                    {event.ip_address && <span>{t('securitySettings.ip')}: {event.ip_address}</span>}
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
      </Card>

      {/* 双因素认证 */}
      <Card
        title={t('securitySettings.twoFactor')}
        size="small"
      >
        <Space>
          <Switch
            checked={twoFactorEnabled}
            onChange={handleToggleTwoFactor}
            checkedChildren={<CheckCircleOutlined />}
            unCheckedChildren={<UnlockOutlined />}
          />
          <span>{twoFactorEnabled ? t('securitySettings.enabled') : t('securitySettings.disabled')}</span>
        </Space>
      </Card>

      {/* 访问控制 */}
      <Card
        title={
          <Space>
            <LockOutlined />
            {projectId ? t('securitySettings.projectAccessControl') : t('securitySettings.systemAccessControl')}
          </Space>
        }
        extra={
          <Button onClick={() => setAccessModalVisible(true)}>
            {t('securitySettings.configure')}
          </Button>
        }
        size="small"
      >
        {accessControl ? (
          <Space direction="vertical" style={{ width: '100%' }}>
            <div>
              <strong>{t('securitySettings.accessLevel')}:</strong>
              <Tag color={accessControl.access_level === 'public' ? 'green' : 'red'}>
                {accessControl.access_level === 'public' ? t('securitySettings.public') : t('securitySettings.private')}
              </Tag>
            </div>
            {accessControl.access_level === 'private' && accessControl.allowed_users && (
              <div>
                <strong>{t('securitySettings.allowedUsers')}:</strong>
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
            message={t('securitySettings.notConfigured')}
            description={projectId ? t('securitySettings.projectDefaultAccess') : t('securitySettings.systemDefaultAccess')}
            type="info"
            showIcon
          />
        )}
      </Card>

      {/* 访问控制配置弹窗 */}
      <Modal
        title={t('securitySettings.configureAccess')}
        open={accessModalVisible}
        onCancel={() => setAccessModalVisible(false)}
        onOk={async () => {
          try {
            const values = await form.validateFields()
            await handleSetAccessControl(values)
          } catch (error) {
            console.error(t('securitySettings.messages.toggleTwoFactorFailed'), ':', error)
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
            label={t('securitySettings.accessLevel')}
            rules={[{ required: true, message: t('securitySettings.validation.selectAccessLevel') }]}
          >
            <Select>
              <Select.Option value="public">{t('securitySettings.publicOption')}</Select.Option>
              <Select.Option value="private">{t('securitySettings.privateOption')}</Select.Option>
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
                  label={t('securitySettings.allowedUsers')}
                  rules={[{ required: true, message: t('securitySettings.validation.selectUsers') }]}
                >
                  <Select mode="tags" placeholder={t('securitySettings.validation.selectUsers')} />
                </Form.Item>
              ) : null
            }
          </Form.Item>
        </Form>
      </Modal>
    </Space>
  )
}

export default SecuritySettings
