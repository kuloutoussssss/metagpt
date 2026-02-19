import { useState, useCallback } from 'react'

/**
 * 模态框状态管理 Hook
 */
export const useModal = (initialState = false) => {
  const [visible, setVisible] = useState(initialState)
  
  const open = useCallback(() => setVisible(true), [])
  const close = useCallback(() => setVisible(false), [])
  const toggle = useCallback(() => setVisible(prev => !prev), [])
  
  return { 
    visible, 
    open, 
    close, 
    toggle, 
    setVisible 
  }
}

export default useModal
