/**
 * LLM配置组件
 * 显示LLM配置、测试、保存
 */
import React from 'react';
import { Form, Input, Select, Button, Card, Space, Statistic, Row, Col, Alert, Tag } from 'antd';
import { FolderOutlined, ThunderboltOutlined, ApiOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useI18n } from '../../contexts/I18nContext';
import messageHelper from '../../utils/messageHelper';

const { Option } = Select;

const LLMConfig = ({
  llmConfig,
  llmProviders,
  selectedProvider,
  llmConfigured,
  testLoading,
  testResult,
  outputDir,
  onConfigChange,
  onProviderChange,
  onSave,
  onTest,
  onOutputDirChange
}) => {
  const { t } = useI18n();

  const handleSave = async () => {
    try {
      await onSave();
    } catch (error) {
      messageHelper.error('Failed to save LLM configuration', error);
    }
  };

  const handleTest = async () => {
    try {
      await onTest();
    } catch (error) {
      messageHelper.error('Test request failed', error);
    }
  };

  return (
    <Space direction="vertical" style={{ width: '100%' }} size="large">
      {/* LLM 配置 */}
      <Card title={t('modal.aiConfig')}>
        <Space direction="vertical" style={{ width: '100%' }} size="large">
          <Alert
            message="LLM Configuration"
            description="Configure LLM API to use AI for generating project code and documents. Ensure API Key is valid with sufficient quota."
            type="info"
            showIcon
          />

          <Form layout="vertical">
            <Form.Item label="LLM Provider">
              <Select
                value={selectedProvider}
                onChange={onProviderChange}
                placeholder="Select LLM Provider"
              >
                {llmProviders.map(provider => (
                  <Option key={provider.key} value={provider.key}>
                    {provider.name}
                    {provider.has_api_key ? (
                      <Tag color="success" style={{ marginLeft: 8 }}>{t('modal.llmConfigured')}</Tag>
                    ) : (
                      <Tag color="warning" style={{ marginLeft: 8 }}>{t('modal.notSet')}</Tag>
                    )}
                  </Option>
                ))}
              </Select>
            </Form.Item>

            <Form.Item label="API Base">
              <Input
                value={llmConfig.apiBase}
                onChange={(e) => onConfigChange({ ...llmConfig, apiBase: e.target.value })}
                placeholder="https://api.openai.com/v1"
              />
            </Form.Item>

            <Form.Item label="Model">
              <Select
                value={llmConfig.model}
                onChange={(value) => onConfigChange({ ...llmConfig, model: value })}
                placeholder="Select Model"
              >
                {llmProviders.find(p => p.key === selectedProvider)?.models?.map(model => (
                  <Option key={model.value} value={model.value}>
                    {model.label}
                  </Option>
                ))}
              </Select>
            </Form.Item>

            <Form.Item label="Temperature">
              <Input
                type="number"
                min={0}
                max={2}
                step={0.1}
                value={llmConfig.temperature}
                onChange={(e) => onConfigChange({ ...llmConfig, temperature: parseFloat(e.target.value) })}
                placeholder="0.7"
              />
            </Form.Item>

            <Form.Item label="Max Tokens">
              <Input
                type="number"
                min={1}
                step={100}
                value={llmConfig.maxTokens}
                onChange={(e) => onConfigChange({ ...llmConfig, maxTokens: parseInt(e.target.value) })}
                placeholder="2000"
              />
            </Form.Item>
          </Form>

          <Space>
            <Button
              type="primary"
              icon={<ThunderboltOutlined />}
              onClick={handleSave}
            >
              {t('modal.saveConfig')}
            </Button>
            <Button
              icon={<ApiOutlined />}
              onClick={handleTest}
              loading={testLoading}
            >
              {t('modal.testConnection')}
            </Button>
          </Space>

          {testResult && (
            <Card size="small">
              <Row gutter={16}>
                <Col span={8}>
                  <Statistic
                    title="Test Status"
                    value={testResult.success ? 'Success' : 'Failed'}
                    valueStyle={{ color: testResult.success ? '#3f8600' : '#cf1322' }}
                    prefix={testResult.success ? <CheckCircleOutlined /> : <ApiOutlined />}
                  />
                </Col>
                <Col span={16}>
                  <div style={{ marginTop: 8 }}>
                    <strong>Response Time:</strong> {testResult.response_time || '-'}ms
                  </div>
                  <div style={{ marginTop: 4 }}>
                    <strong>Message:</strong> {testResult.message || '-'}
                  </div>
                </Col>
              </Row>
            </Card>
          )}
        </Space>
      </Card>
    </Space>
  );
};

export default LLMConfig;
