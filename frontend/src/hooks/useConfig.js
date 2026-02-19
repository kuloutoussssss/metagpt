import { useState, useEffect, useCallback } from 'react'
import axios from 'axios'
import messageHelper from '../utils/messageHelper'

export const useConfig = () => {
  const [outputDir, setOutputDir] = useState('')
  const [configVisible, setConfigVisible] = useState(false)

  const fetchConfig = useCallback(async () => {
    try {
      const response = await axios.get('/api/config')
      setOutputDir(response.data.default_output_dir)
      return response.data
    } catch (error) {
      console.error('获取配置失败:', error)
      setOutputDir('./projects')
      return { default_output_dir: './projects', llm: { configured: false } }
    }
  }, [])

  const saveConfig = useCallback(async (dir) => {
    try {
      await axios.post('/api/config', { default_output_dir: dir })
      messageHelper.success('配置已保存')
      return true
    } catch (error) {
      messageHelper.error('保存配置失败', error)
      return false
    }
  }, [])

  return {
    outputDir,
    setOutputDir,
    configVisible,
    setConfigVisible,
    fetchConfig,
    saveConfig
  }
}
