import React, { createContext, useContext, useState, useEffect } from 'react'
import zhCN from '../locales/zh-CN.json'
import enUS from '../locales/en-US.json'

const I18nContext = createContext()

const locales = {
  'zh-CN': zhCN,
  'en-US': enUS
}

export const I18nProvider = ({ children }) => {
  const [locale, setLocale] = useState(() => {
    // 从localStorage读取语言设置，默认为中文
    const saved = localStorage.getItem('locale')
    return saved && locales[saved] ? saved : 'zh-CN'
  })

  const [messages, setMessages] = useState(locales[locale])

  useEffect(() => {
    // 保存语言设置到localStorage
    localStorage.setItem('locale', locale)
    setMessages(locales[locale])
  }, [locale])

  const t = (key, params = {}) => {
    const keys = key.split('.')
    let value = messages

    for (const k of keys) {
      if (value && typeof value === 'object' && k in value) {
        value = value[k]
      } else {
        return key // 返回原始key如果找不到翻译
      }
    }

    if (typeof value === 'string') {
      // 支持参数替换
      return Object.keys(params).reduce(
        (str, param) => str.replace(`{${param}}`, params[param]),
        value
      )
    }

    return key
  }

  const changeLocale = (newLocale) => {
    if (locales[newLocale]) {
      setLocale(newLocale)
    }
  }

  return (
    <I18nContext.Provider value={{ locale, changeLocale, t }}>
      {children}
    </I18nContext.Provider>
  )
}

export const useI18n = () => {
  const context = useContext(I18nContext)
  if (!context) {
    throw new Error('useI18n must be used within I18nProvider')
  }
  return context
}

export default I18nContext
