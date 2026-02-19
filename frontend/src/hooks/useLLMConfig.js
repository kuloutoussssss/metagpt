import { useState } from 'react'
import axios from 'axios'
import messageHelper from '../utils/messageHelper'

export const useLLMConfig = () => {
  const [llmConfig, setLlmConfig] = useState({
    apiKey: '',
    apiBase: 'https://api.openai.com/v1',
    model: 'gpt-3.5-turbo',
    temperature: 0.7,
    maxTokens: 2000
  })
  const [llmConfigured, setLlmConfigured] = useState(false)
  const [llmProviders, setLlmProviders] = useState([])
  const [selectedProvider, setSelectedProvider] = useState(null)
  const [testLoading, setTestLoading] = useState(false)
  const [testResult, setTestResult] = useState(null)

  const fetchLlmProviders = async () => {
    try {
      console.log('[DEBUG] 开始获取 LLM 提供商列表')
      const response = await axios.get('/api/llm/providers')
      console.log('[DEBUG] 获取到提供商列表:', response.data)
      console.log('[DEBUG] 提供商数量:', response.data.providers?.length || 0)
      setLlmProviders(response.data.providers || [])

      // 检查是否有已配置的提供商
      const hasConfiguredProvider = response.data.providers?.some(p => p.has_api_key)
      setLlmConfigured(hasConfiguredProvider)
      console.log('[DEBUG] LLM 配置状态:', hasConfiguredProvider ? '已配置' : '未配置')

      if (response.data.providers?.length > 0) {
        const provider = response.data.providers.find(p => p.key === 'openai') || response.data.providers[0]
        setSelectedProvider(provider.key)
        setLlmConfig({
          apiKey: '',
          apiBase: provider.api_base,
          model: provider.models[0]?.value || 'gpt-3.5-turbo',
          temperature: 0.7,
          maxTokens: 2000
        })
      }
    } catch (error) {
      console.error('[ERROR] 获取 LLM 提供商失败:', error)
      console.error('[ERROR] 错误详情:', error.response?.data)
      messageHelper.error('获取 LLM 提供商失败', error)
      setLlmConfigured(false) // 获取失败时设置为未配置

      // 使用默认提供商
      const defaultProviders = [
        {
          key: 'openai',
          name: 'OpenAI',
          api_base: 'https://api.openai.com/v1',
          models: [
            { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo' },
            { value: 'gpt-4', label: 'GPT-4' }
          ],
          has_api_key: false
        }
      ]
      setLlmProviders(defaultProviders)
      setSelectedProvider('openai')
      setLlmConfig({
        apiKey: '',
        apiBase: 'https://api.openai.com/v1',
        model: 'gpt-3.5-turbo',
        temperature: 0.7,
        maxTokens: 2000
      })
    }
  }

  const handleLlmConfigSave = async () => {
    try {
      const response = await axios.post('/api/llm/config', {
        api_base: llmConfig.apiBase,
        model: llmConfig.model,
        temperature: llmConfig.temperature,
        max_tokens: llmConfig.maxTokens
      })
      messageHelper.success(response.data.message)
      setLlmConfigured(true)
      return true
    } catch (error) {
      messageHelper.error('保存 LLM 配置失败', error)
      return false
    }
  }

  const handleTestLlm = async () => {
    setTestLoading(true)
    setTestResult(null)
    try {
      const response = await axios.post('/api/llm/test', {
        api_base: llmConfig.apiBase,
        model: llmConfig.model,
        temperature: llmConfig.temperature,
        max_tokens: llmConfig.maxTokens
      })
      setTestResult(response.data)
      if (response.data.success) {
        messageHelper.success('LLM 配置测试成功！')
      } else {
        messageHelper.error('LLM 配置测试失败: ' + response.data.message)
      }
    } catch (error) {
      setTestResult({ success: false, message: '测试请求失败: ' + error.message })
      messageHelper.error('测试请求失败')
    } finally {
      setTestLoading(false)
    }
  }

  const handleProviderChange = async (providerKey) => {
    const provider = llmProviders.find(p => p.key === providerKey)
    if (provider) {
      if (!provider.has_api_key) {
        messageHelper.warning(`提供商 ${provider.name} 尚未配置 API Key，请在 .env 文件中配置`)
      }
      setSelectedProvider(providerKey)
      setLlmConfig(prev => ({
        ...prev,
        apiBase: provider.api_base,
        model: provider.models[0]?.value || 'gpt-3.5-turbo'
      }))
    }
  }

  const setLlmConfiguredFromResponse = (configured) => {
    setLlmConfigured(configured)
  }

  return {
    llmConfig,
    setLlmConfig,
    llmConfigured,
    setLlmConfigured: setLlmConfiguredFromResponse,
    llmProviders,
    selectedProvider,
    testLoading,
    testResult,
    setTestResult,
    fetchLlmProviders,
    handleLlmConfigSave,
    handleTestLlm,
    handleProviderChange
  }
}
