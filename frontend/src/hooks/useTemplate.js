import { useState, useCallback } from 'react'
import messageHelper from '../utils/messageHelper'

export const useTemplate = (form) => {
  const [templateModalVisible, setTemplateModalVisible] = useState(false)
  const [templateCreatorVisible, setTemplateCreatorVisible] = useState(false)
  const [selectedTemplate, setSelectedTemplate] = useState(null)

  const handleSelectTemplate = useCallback((template) => {
    setSelectedTemplate(template)
    form.setFieldsValue({
      requirement: template.requirement_template,
      techStack: template.tech_stack,
      projectType: template.category
    })
    setTemplateModalVisible(false)
    messageHelper.success(`已选择模板: ${template.name}`)
  }, [form])

  return {
    templateModalVisible,
    setTemplateModalVisible,
    templateCreatorVisible,
    setTemplateCreatorVisible,
    selectedTemplate,
    setSelectedTemplate,
    handleSelectTemplate
  }
}
