/**
 * 项目创建表单组件
 * 用于创建新项目
 */
import React from 'react';
import { Form, Input, Select, Button, Card, Space, Tag } from 'antd';
import { RocketOutlined, AppstoreOutlined } from '@ant-design/icons';

const { TextArea } = Input;
const { Option } = Select;

const ProjectCreator = ({
  form,
  loading,
  projectStatus,
  selectedTemplate,
  onStartProject,
  onTemplateClick,
  useCache,
  onCacheChange
}) => {
  return (
    <Card
      title={
        <Space>
          <RocketOutlined />
          <span>创建新项目</span>
        </Space>
      }
      extra={form?.getFieldValue('projectId') && (
        <Tag color={projectStatus === 'completed' ? 'success' : 'processing'}>
          当前项目: {form?.getFieldValue('projectId')}
        </Tag>
      )}
    >
      <Form
        form={form}
        layout="vertical"
        onFinish={onStartProject}
        initialValues={{
          techStack: 'Python',
          projectType: 'Web应用'
        }}
      >
        <Form.Item label="项目模板">
          <Space>
            <Button
              icon={<AppstoreOutlined />}
              onClick={onTemplateClick}
              disabled={loading || projectStatus === 'processing'}
            >
              选择模板
            </Button>
            {selectedTemplate && (
              <Tag color="blue" closable onClose={() => onTemplateClick(null)}>
                {selectedTemplate.name}
              </Tag>
            )}
          </Space>
        </Form.Item>

        <Form.Item
          label="项目需求"
          name="requirement"
          rules={[{ required: true, message: '请输入项目需求' }]}
        >
          <TextArea
            rows={4}
            placeholder="例如: 开发一个在线聊天应用,支持实时消息、群聊、文件传输等功能"
            disabled={loading || projectStatus === 'processing'}
          />
        </Form.Item>

        <Form.Item
          label="技术栈"
          name="techStack"
          rules={[{ required: true, message: '请选择技术栈' }]}
        >
          <Select placeholder="选择技术栈" disabled={loading || projectStatus === 'processing'}>
            <Option value="Python">Python</Option>
            <Option value="Node.js">Node.js</Option>
            <Option value="Go">Go</Option>
            <Option value="Java">Java</Option>
            <Option value="PHP">PHP</Option>
            <Option value="Ruby">Ruby</Option>
            <Option value=".NET">.NET</Option>
            <Option value="React">React (前端)</Option>
            <Option value="Vue">Vue (前端)</Option>
          </Select>
        </Form.Item>

        <Form.Item
          label="项目类型"
          name="projectType"
          rules={[{ required: true, message: '请选择项目类型' }]}
        >
          <Select placeholder="选择项目类型" disabled={loading || projectStatus === 'processing'}>
            <Option value="Web应用">Web 应用</Option>
            <Option value="移动应用">移动应用</Option>
            <Option value="API服务">API 服务</Option>
            <Option value="数据分析">数据分析</Option>
            <Option value="工具软件">工具软件</Option>
          </Select>
        </Form.Item>

        <Form.Item label="缓存设置">
          <Space>
            <Tag
              color={useCache ? 'green' : 'default'}
              style={{ cursor: 'pointer' }}
              onClick={() => onCacheChange(!useCache)}
            >
              {useCache ? '✓ 已启用' : '未启用'}
            </Tag>
            <span>使用智能缓存（节省 API 调用成本）</span>
          </Space>
        </Form.Item>

        <Form.Item>
          <Button
            type="primary"
            htmlType="submit"
            icon={<RocketOutlined />}
            loading={loading}
            disabled={projectStatus === 'processing'}
            size="large"
            block
          >
            {projectStatus === 'processing' ? '项目进行中...' : '启动 AI 开发团队'}
          </Button>
        </Form.Item>
      </Form>
    </Card>
  );
};

export default ProjectCreator;
