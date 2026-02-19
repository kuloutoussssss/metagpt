import React, { useState } from 'react';
import { Modal, Form, Input, Select, Button, Space, Typography, Card, Row, Col, Tag, Divider } from 'antd';
import { PlusOutlined, DeleteOutlined, AppstoreOutlined } from '@ant-design/icons';
import { useI18n } from '../contexts/I18nContext';
import messageHelper from '../utils/messageHelper';

const { TextArea } = Input;
const { Option } = Select;
const { Title, Text } = Typography;

const TemplateCreator = ({ visible, onCancel, onSuccess }) => {
  const { t } = useI18n();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [features, setFeatures] = useState(['']);
  const [structure, setStructure] = useState({
    frontend: [''],
    backend: ['']
  });

  const handleSubmit = async (values) => {
    try {
      setLoading(true);

      // 过滤空的特征和结构项
      const validFeatures = features.filter(f => f.trim());
      const validStructure = {
        frontend: structure.frontend.filter(f => f.trim()),
        backend: structure.backend.filter(f => f.trim())
      };

      const templateData = {
        ...values,
        features: validFeatures,
        structure: validStructure
      };

      const response = await fetch('/api/templates', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(templateData)
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || t('templateCreator.createFailed'));
      }

      const result = await response.json();
      messageHelper.success(t('templateCreator.createSuccess'));
      form.resetFields();
      setFeatures(['']);
      setStructure({ frontend: [''], backend: [''] });
      onSuccess(result.template);
    } catch (error) {
      console.error(t('templateCreator.createFailed'), ':', error);
      messageHelper.error(error.message || t('templateCreator.createFailed'), error);
    } finally {
      setLoading(false);
    }
  };

  const addFeature = () => {
    setFeatures([...features, '']);
  };

  const removeFeature = (index) => {
    const newFeatures = features.filter((_, i) => i !== index);
    setFeatures(newFeatures);
  };

  const updateFeature = (index, value) => {
    const newFeatures = [...features];
    newFeatures[index] = value;
    setFeatures(newFeatures);
  };

  const addStructureItem = (type) => {
    setStructure({
      ...structure,
      [type]: [...structure[type], '']
    });
  };

  const removeStructureItem = (type, index) => {
    setStructure({
      ...structure,
      [type]: structure[type].filter((_, i) => i !== index)
    });
  };

  const updateStructureItem = (type, index, value) => {
    setStructure({
      ...structure,
      [type]: structure[type].map((item, i) => i === index ? value : item)
    });
  };

  return (
    <Modal
      title={
        <Space>
          <AppstoreOutlined />
          <span>{t('templateCreator.title')}</span>
        </Space>
      }
      open={visible}
      onCancel={onCancel}
      footer={null}
      width={800}
    >
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={{
          tech_stack: 'Python',
          category: 'Web应用'
        }}
      >
        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="id"
              label={t('templateCreator.templateId')}
              rules={[
                { required: true, message: t('templateCreator.validation.idRequired') },
                { pattern: /^[a-z0-9_-]+$/, message: t('templateCreator.validation.idPattern') }
              ]}
            >
              <Input placeholder={t('templateCreator.templateIdPlaceholder')} />
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="name"
              label={t('templateCreator.templateName')}
              rules={[{ required: true, message: t('templateCreator.validation.nameRequired') }]}
            >
              <Input placeholder={t('templateCreator.templateNamePlaceholder')} />
            </Form.Item>
          </Col>
        </Row>

        <Form.Item
          name="description"
          label={t('templateCreator.templateDescription')}
          rules={[{ required: true, message: t('templateCreator.validation.descriptionRequired') }]}
        >
          <TextArea rows={3} placeholder={t('templateCreator.templateDescriptionPlaceholder')} />
        </Form.Item>

        <Row gutter={16}>
          <Col span={12}>
            <Form.Item
              name="tech_stack"
              label={t('templateCreator.techStack')}
              rules={[{ required: true, message: t('templateCreator.validation.techStackRequired') }]}
            >
              <Select placeholder={t('templateCreator.selectTechStack')}>
                <Option value="Python">Python</Option>
                <Option value="Node.js">Node.js</Option>
                <Option value="Go">Go</Option>
                <Option value="Java">Java</Option>
                <Option value="React">React (前端)</Option>
                <Option value="Vue">Vue (前端)</Option>
              </Select>
            </Form.Item>
          </Col>
          <Col span={12}>
            <Form.Item
              name="category"
              label={t('templateCreator.category')}
              rules={[{ required: true, message: t('templateCreator.validation.categoryRequired') }]}
            >
              <Select placeholder={t('templateCreator.selectCategory')}>
                <Option value="Web应用">Web应用</Option>
                <Option value="移动应用">移动应用</Option>
                <Option value="API服务">API服务</Option>
                <Option value="数据分析">数据分析</Option>
                <Option value="工具软件">工具软件</Option>
              </Select>
            </Form.Item>
          </Col>
        </Row>

        <Card size="small" title={t('templateCreator.templateFeatures')} style={{ marginBottom: 16 }}>
          <Space direction="vertical" style={{ width: '100%' }}>
            {features.map((feature, index) => (
              <Space key={index} style={{ width: '100%' }}>
                <Input
                  value={feature}
                  onChange={(e) => updateFeature(index, e.target.value)}
                  placeholder={t('templateCreator.featurePlaceholder')}
                  style={{ flex: 1 }}
                />
                {features.length > 1 && (
                  <Button
                    type="text"
                    danger
                    icon={<DeleteOutlined />}
                    onClick={() => removeFeature(index)}
                  >
                    {t('templateCreator.delete')}
                  </Button>
                )}
              </Space>
            ))}
            <Button
              type="dashed"
              icon={<PlusOutlined />}
              onClick={addFeature}
              block
            >
              {t('templateCreator.addFeature')}
            </Button>
          </Space>
        </Card>

        <Card size="small" title={t('templateCreator.projectStructure')} style={{ marginBottom: 16 }}>
          <Space direction="vertical" style={{ width: '100%' }} size="large">
            <div>
              <Text strong>{t('templateCreator.frontendPages')}</Text>
              <Space direction="vertical" style={{ width: '100%', marginTop: 8 }}>
                {structure.frontend.map((item, index) => (
                  <Space key={index} style={{ width: '100%' }}>
                    <Input
                      value={item}
                      onChange={(e) => updateStructureItem('frontend', index, e.target.value)}
                      placeholder={t('templateCreator.frontendPagePlaceholder')}
                      style={{ flex: 1 }}
                    />
                    {structure.frontend.length > 1 && (
                      <Button
                        type="text"
                        danger
                        icon={<DeleteOutlined />}
                        onClick={() => removeStructureItem('frontend', index)}
                      >
                        {t('templateCreator.delete')}
                      </Button>
                    )}
                  </Space>
                ))}
                <Button
                  type="dashed"
                  icon={<PlusOutlined />}
                  onClick={() => addStructureItem('frontend')}
                  block
                  size="small"
                >
                  {t('templateCreator.addFrontendPage')}
                </Button>
              </Space>
            </div>

            <Divider />

            <div>
              <Text strong>{t('templateCreator.backendModules')}</Text>
              <Space direction="vertical" style={{ width: '100%', marginTop: 8 }}>
                {structure.backend.map((item, index) => (
                  <Space key={index} style={{ width: '100%' }}>
                    <Input
                      value={item}
                      onChange={(e) => updateStructureItem('backend', index, e.target.value)}
                      placeholder={t('templateCreator.backendModulePlaceholder')}
                      style={{ flex: 1 }}
                    />
                    {structure.backend.length > 1 && (
                      <Button
                        type="text"
                        danger
                        icon={<DeleteOutlined />}
                        onClick={() => removeStructureItem('backend', index)}
                      >
                        {t('templateCreator.delete')}
                      </Button>
                    )}
                  </Space>
                ))}
                <Button
                  type="dashed"
                  icon={<PlusOutlined />}
                  onClick={() => addStructureItem('backend')}
                  block
                  size="small"
                >
                  {t('templateCreator.addBackendModule')}
                </Button>
              </Space>
            </div>
          </Space>
        </Card>

        <Form.Item
          name="requirement_template"
          label={t('templateCreator.requirementTemplate')}
          rules={[{ required: true, message: t('templateCreator.validation.requirementRequired') }]}
        >
          <TextArea
            rows={6}
            placeholder={t('templateCreator.requirementTemplatePlaceholder')}
          />
        </Form.Item>

        <Form.Item>
          <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
            <Button onClick={onCancel}>
              {t('templateCreator.cancel')}
            </Button>
            <Button type="primary" htmlType="submit" loading={loading}>
              {t('templateCreator.createTemplate')}
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default TemplateCreator;
