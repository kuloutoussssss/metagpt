import { Card, Button, Space, Alert, Tag, List, Statistic, Row, Col, Empty, Typography, Tabs } from 'antd'
import React, { useState, useEffect } from 'react'
import { AppstoreOutlined, DatabaseOutlined, ClockCircleOutlined, CheckCircleOutlined, BugOutlined, ClearOutlined, SyncOutlined, ApiOutlined, PlusOutlined } from '@ant-design/icons'
import { useCacheAudit } from '../hooks/useCacheAudit'
import { useI18n } from '../contexts/I18nContext'

const { Text, Paragraph } = Typography

const SystemManagement = ({
  templateModalVisible,
  setTemplateModalVisible,
  templateCreatorVisible,
  setTemplateCreatorVisible,
  selectedTemplate,
  newFeaturesTabActiveKey,
  handleNewFeaturesTabChange,
  handleSelectTemplate,
  form
}) => {
  const { t } = useI18n()
  const { cacheStats, auditLogs, auditStats, handleClearCache, refreshAudit, fetchCacheStats } = useCacheAudit()

  // 页面加载时初始化缓存统计
  useEffect(() => {
    fetchCacheStats()
  }, [fetchCacheStats])




  

  

  

  

  



  
  return (
    <Tabs activeKey={newFeaturesTabActiveKey} onChange={handleNewFeaturesTabChange} items={[
      {
        key: 'templates',
        label: (
          <span>
            <AppstoreOutlined />
            {t('system.templates')}
          </span>
        ),
        children: (
          <Card title={t('system.templatesLibrary')} extra={
            <Space>
              <Button
                icon={<PlusOutlined />}
                onClick={() => setTemplateCreatorVisible(true)}
              >
                {t('system.addTemplate')}
              </Button>
              <Button
                type="primary"
                icon={<AppstoreOutlined />}
                onClick={() => setTemplateModalVisible(true)}
              >
                {t('system.viewAllTemplates')}
              </Button>
            </Space>
          }>
            <Alert
              message={t('system.templateUsage')}
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
            />

            {selectedTemplate && (
              <Card
                size="small"
                title={t('system.selectedTemplate')}
                extra={<Tag color="blue">{selectedTemplate.tech_stack}</Tag>}
                style={{ marginBottom: 16 }}
              >
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Text strong>{selectedTemplate.name}</Text>
                  <Paragraph type="secondary">{selectedTemplate.description}</Paragraph>
                </Space>
              </Card>
            )}

            <Alert
              message={t('system.hint')}
              description={t('system.templateHint')}
              type="info"
              showIcon
            />
          </Card>
        )
      },
      {
        key: 'cache',
        label: (
          <span>
            <DatabaseOutlined />
            {t('system.cacheManagement')}
          </span>
        ),
        children: (
          <Card title={t('system.smartCache')} extra={
            <Space>
              <Button
                icon={<SyncOutlined />}
                onClick={refreshAudit}
              >
                {t('system.refresh')}
              </Button>
              <Button
                icon={<ClearOutlined />}
                onClick={handleClearCache}
              >
                {t('system.clearCache')}
              </Button>
            </Space>
          }>
            {cacheStats ? (
              <Space direction="vertical" style={{ width: '100%' }} size="large">
                <Row gutter={16}>
                  <Col span={8}>
                    <Statistic
                      title={t('system.totalEntries')}
                      value={cacheStats.total_entries}
                      prefix={<DatabaseOutlined />}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title={t('system.activeEntries')}
                      value={cacheStats.active_entries}
                      valueStyle={{ color: '#3f8600' }}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title={t('system.diskUsage')}
                      value={cacheStats.disk_size_mb}
                      suffix="MB"
                      precision={2}
                    />
                  </Col>
                </Row>

                <Alert
                  message={t('system.hint')}
                  description={t('system.cacheDescription', { ttl: cacheStats.ttl_hours })}
                  type="info"
                  showIcon
                />
              </Space>
            ) : (
              <Empty description={t('system.refreshToView')} />
            )}
          </Card>
        )
      },

            

            

      {
        key: 'audit',
        label: (
          <span>
            <ClockCircleOutlined />
            {t('system.auditLog')}
          </span>
        ),
        children: (
          <Card title={t('system.systemAuditLog')} extra={
            <Button
              icon={<SyncOutlined />}
              onClick={refreshAudit}
            >
              {t('system.refresh')}
            </Button>
          }>
            {auditStats && (
              <Row gutter={16} style={{ marginBottom: 24 }}>
                <Col span={6}>
                  <Statistic
                    title={t('system.totalOperations')}
                    value={auditStats.total_operations}
                    prefix={<ApiOutlined />}
                  />
                </Col>
                <Col span={6}>
                  <Statistic
                    title={t('system.successRate')}
                    value={auditStats.success_rate}
                    suffix="%"
                    valueStyle={{ color: '#3f8600' }}
                  />
                </Col>
                <Col span={6}>
                  <Statistic
                    title={t('system.failedOperations')}
                    value={auditStats.failed_operations}
                    valueStyle={{ color: '#cf1322' }}
                  />
                </Col>
                <Col span={6}>
                  <Statistic
                    title={t('system.period')}
                    value={auditStats.period_days}
                    suffix={t('system.days')}
                  />
                </Col>
              </Row>
            )}

            <List
              header={<strong>{t('system.recentOperations')}</strong>}
              dataSource={auditLogs.slice(0, 20)}
              renderItem={(log) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={
                      log.status === 'success' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> : <BugOutlined style={{ color: '#ff4d4f' }} />
                    }
                    title={
                      <Space>
                        <Tag color={log.status === 'success' ? 'success' : 'error'}>
                          {log.action}
                        </Tag>
                        {log.resource_type && <Tag>{log.resource_type}</Tag>}
                      </Space>
                    }
                    description={
                      <Space direction="vertical" size={0}>
                        <Text type="secondary">
                          {new Date(log.created_at).toLocaleString()}
                        </Text>
                        {log.details && (
                          <Text type="secondary" style={{ fontSize: '12px' }}>
                            {JSON.stringify(log.details)}
                          </Text>
                        )}
                      </Space>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        )
      }
    ]} />
  )
}

export default SystemManagement
