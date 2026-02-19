import { useState, useCallback } from 'react'
import messageHelper from '../utils/messageHelper'

/**
 * 统一的 API 请求 Hook
 * 处理 loading、错误、消息提示
 */
export const useApiRequest = () => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const request = useCallback(async (apiCall, options = {}) => {
    const { 
      successMsg, 
      errorMsg, 
      onSuccess, 
      onError,
      silent = false 
    } = options
    
    setLoading(true)
    setError(null)
    
    try {
      const result = await apiCall()
      
      if (successMsg && !silent) {
        messageHelper.success(successMsg)
      }
      
      if (onSuccess) {
        onSuccess(result)
      }
      
      return result
    } catch (err) {
      const msg = errorMsg || err.message || '请求失败'
      
      if (!silent) {
        messageHelper.error(msg)
      }
      
      setError(err)
      
      if (onError) {
        onError(err)
      }
      
      throw err
    } finally {
      setLoading(false)
    }
  }, [])

  return { loading, error, request }
}

export default useApiRequest
