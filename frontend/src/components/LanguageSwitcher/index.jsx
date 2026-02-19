import React from 'react'
import { Select } from 'antd'
import { GlobalOutlined } from '@ant-design/icons'
import { useI18n } from '../../contexts/I18nContext'

const { Option } = Select

const LanguageSwitcher = () => {
  const { locale, changeLocale } = useI18n()

  const languages = [
    { code: 'zh-CN', name: '简体中文' },
    { code: 'en-US', name: 'English' }
  ]

  return (
    <Select
      value={locale}
      onChange={changeLocale}
      style={{ width: 120 }}
      suffixIcon={<GlobalOutlined />}
    >
      {languages.map(lang => (
        <Option key={lang.code} value={lang.code}>
          {lang.name}
        </Option>
      ))}
    </Select>
  )
}

export default LanguageSwitcher
