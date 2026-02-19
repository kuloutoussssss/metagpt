import React, { useState, useEffect } from 'react'
import { Card, Select, List, Tag, Button, Modal, Typography, Space } from 'antd'
import { AppstoreOutlined, TagOutlined, CheckOutlined } from '@ant-design/icons'
import { useI18n } from '../contexts/I18nContext'

const { Option } = Select
const { Title, Paragraph, Text } = Typography

function TemplateSelector({ onSelectTemplate, projectType }) {
  const { t } = useI18n()
  const [templates, setTemplates] = useState([])
  const [categories, setCategories] = useState([])
  const [techStacks, setTechStacks] = useState([])
  const [selectedCategory, setSelectedCategory] = useState(null)
  const [selectedTechStack, setSelectedTechStack] = useState(null)
  const [selectedTemplate, setSelectedTemplate] = useState(null)
  const [previewVisible, setPreviewVisible] = useState(false)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchTemplates()
  }, [])

  // 当 projectType 变化时，自动设置对应的分类
  useEffect(() => {
    if (projectType && categories.includes(projectType)) {
      setSelectedCategory(projectType)
    }
  }, [projectType, categories])

  useEffect(() => {
    let filtered = templates

    if (selectedCategory) {
      filtered = filtered.filter(t => t.category === selectedCategory)
    }

    if (selectedTechStack) {
      filtered = filtered.filter(t => t.tech_stack === selectedTechStack)
    }

    setFilteredTemplates(filtered)
  }, [selectedCategory, selectedTechStack, templates])

  const [filteredTemplates, setFilteredTemplates] = useState([])

  const fetchTemplates = async () => {
    try {
      setLoading(true)
      const response = await fetch('/api/templates')
      const data = await response.json()
      setTemplates(data.templates || [])

      // 提取分类和技术栈
      const cats = [...new Set(data.templates?.map(t => t.category) || [])]
      const stacks = [...new Set(data.templates?.map(t => t.tech_stack) || [])]

      setCategories(cats)
      setTechStacks(stacks)
      setFilteredTemplates(data.templates || [])
    } catch (error) {
      console.error(t('templateCreator.createFailed'), error)
    } finally {
      setLoading(false)
    }
  }

  const handleTemplateClick = (template) => {
    setSelectedTemplate(template)
    setPreviewVisible(true)
  }

  const handleSelectTemplate = () => {
    if (selectedTemplate) {
      onSelectTemplate(selectedTemplate)
      setPreviewVisible(false)
    }
  }

  const getTechStackColor = (techStack) => {
    const colors = {
      'Python': 'blue',
      'Node.js': 'green',
      'Go': 'cyan',
      'Java': 'orange'
    }
    return colors[techStack] || 'default'
  }

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Space>
          <Select
            placeholder={t('templateSelector.selectCategory')}
            style={{ width: 150 }}
            allowClear
            onChange={setSelectedCategory}
            value={selectedCategory}
          >
            {categories.map(cat => (
              <Option key={cat} value={cat}>{cat}</Option>
            ))}
          </Select>

          <Select
            placeholder={t('templateSelector.selectTechStack')}
            style={{ width: 150 }}
            allowClear
            onChange={setSelectedTechStack}
            value={selectedTechStack}
          >
            {techStacks.map(stack => (
              <Option key={stack} value={stack}>{stack}</Option>
            ))}
          </Select>

          <Button onClick={fetchTemplates} loading={loading}>
            {t('templateSelector.refresh')}
          </Button>
        </Space>
      </div>

      <List
        grid={{ gutter: 16, xs: 1, sm: 2, md: 3, lg: 3, xl: 3, xxl: 4 }}
        dataSource={filteredTemplates}
        loading={loading}
        renderItem={template => (
          <List.Item>
            <Card
              hoverable
              onClick={() => handleTemplateClick(template)}
              style={{ height: '100%' }}
              actions={[
                <Button
                  type="primary"
                  size="small"
                  icon={<CheckOutlined />}
                  onClick={(e) => {
                    e.stopPropagation()
                    onSelectTemplate(template)
                  }}
                >
                  {t('templateSelector.use')}
                </Button>
              ]}
            >
              <Card.Meta
                title={
                  <Space>
                    <Text strong>{template.name}</Text>
                    <Tag color={getTechStackColor(template.tech_stack)}>
                      {template.tech_stack}
                    </Tag>
                  </Space>
                }
                description={
                  <Paragraph ellipsis={{ rows: 2 }} style={{ marginBottom: 8 }}>
                    {template.description}
                  </Paragraph>
                }
              />

              <div style={{ marginTop: 8 }}>
                <Tag icon={<AppstoreOutlined />} color="purple">
                  {template.category}
                </Tag>
                <Text type="secondary" style={{ fontSize: 12 }}>
                  {t('templateSelector.featuresCount', { count: template.features.length })}
                </Text>
              </div>
            </Card>
          </List.Item>
        )}
      />

      {/* 模板预览模态框 */}
      <Modal
        title={selectedTemplate?.name}
        open={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        width={800}
        footer={[
          <Button key="cancel" onClick={() => setPreviewVisible(false)}>
            {t('templateSelector.cancel')}
          </Button>,
          <Button key="select" type="primary" onClick={handleSelectTemplate}>
            {t('templateSelector.useThisTemplate')}
          </Button>
        ]}
      >
        {selectedTemplate && (
          <div>
            <Space direction="vertical" style={{ width: '100%' }} size="large">
              <div>
                <Title level={5}>{t('templateSelector.description')}</Title>
                <Paragraph>{selectedTemplate.description}</Paragraph>
              </div>

              <div>
                <Title level={5}>{t('templateSelector.techStack')}</Title>
                <Tag color={getTechStackColor(selectedTemplate.tech_stack)}>
                  {selectedTemplate.tech_stack}
                </Tag>
              </div>

              <div>
                <Title level={5}>{t('templateSelector.features')}</Title>
                <List
                  size="small"
                  dataSource={selectedTemplate.features}
                  renderItem={feature => (
                    <List.Item>
                      <Tag icon={<TagOutlined />} color="blue">
                        {feature}
                      </Tag>
                    </List.Item>
                  )}
                />
              </div>

              <div>
                <Title level={5}>{t('templateSelector.projectStructure')}</Title>
                <Card size="small">
                  {Object.entries(selectedTemplate.structure || {}).map(([key, items]) => (
                    <div key={key} style={{ marginBottom: 12 }}>
                      <Text strong style={{ display: 'block', marginBottom: 4 }}>
                        {key}
                      </Text>
                      <List
                        size="small"
                        dataSource={items}
                        renderItem={item => (
                          <List.Item style={{ padding: '4px 0' }}>
                            <Text type="secondary" style={{ fontSize: 12 }}>
                              • {item}
                            </Text>
                          </List.Item>
                        )}
                      />
                    </div>
                  ))}
                </Card>
              </div>

              <div>
                <Title level={5}>{t('templateSelector.requirementTemplate')}</Title>
                <Card size="small">
                  <Paragraph style={{ whiteSpace: 'pre-wrap', maxHeight: 200, overflowY: 'auto' }}>
                    {selectedTemplate.requirement_template}
                  </Paragraph>
                </Card>
              </div>
            </Space>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default TemplateSelector
