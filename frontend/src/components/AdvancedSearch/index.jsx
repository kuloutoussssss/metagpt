import React, { useState, useEffect } from 'react'
import { Modal, Input, Select, Button, Space, List, Tag, Empty, Spin, Tabs, Card, AutoComplete } from 'antd'
import { SearchOutlined, FilterOutlined, HistoryOutlined, ClearOutlined } from '@ant-design/icons'
import axios from '../../axios_config'
import { useI18n } from '../../contexts/I18nContext'
import messageHelper from '../../utils/messageHelper'

const { Search } = Input
const { Option } = Select

const AdvancedSearch = ({ visible, onClose, projectId }) => {
  const { t } = useI18n()
  const [loading, setLoading] = useState(false)
  const [keyword, setKeyword] = useState('')
  const [searchType, setSearchType] = useState('all')
  const [results, setResults] = useState([])
  const [history, setHistory] = useState([])
  const [suggestions, setSuggestions] = useState([])
  const [showFilters, setShowFilters] = useState(false)
  const [filters, setFilters] = useState({
    category: '',
    memory_type: '',
    project_type: '',
    status: '',
    log_type: ''
  })

  const fetchSuggestions = async (value) => {
    if (!value) {
      setSuggestions([])
      return
    }
    try {
      const response = await axios.get('/api/search/suggestions', {
        params: { keyword: value, limit: 10 }
      })
      setSuggestions(response.data.suggestions || [])
    } catch (error) {
      console.error('获取搜索建议失败:', error)
    }
  }

  const fetchHistory = async () => {
    try {
      const response = await axios.get('/api/search/history')
      setHistory(response.data.history || [])
    } catch (error) {
      // API 可能不存在，静默处理
      console.error('[AdvancedSearch] 获取搜索历史失败:', error)
      console.error('[AdvancedSearch] 错误详情:', error.response?.data)
      setHistory([])
    }
  }

  const handleSearch = async () => {
    if (!keyword.trim()) {
      messageHelper.warning(t('advancedSearch.enterKeyword'))
      return
    }
    setLoading(true)
    try {
      const response = await axios.post('/api/search/', {
        keyword,
        search_type: searchType,
        project_id: projectId,
        filters: showFilters ? filters : undefined
      })
      setResults(response.data.results || [])
    } catch (error) {
      console.error('[AdvancedSearch] 搜索失败:', error)
      console.error('[AdvancedSearch] 错误详情:', error.response?.data)
      messageHelper.error(t('advancedSearch.searchFailed') + ': ' + (error.response?.data?.detail || error.message), error)
    } finally {
      setLoading(false)
    }
  }

  const handleClearHistory = async () => {
    try {
      await axios.delete('/api/search/history')
      setHistory([])
    } catch (error) {
      // API 可能不存在，静默处理
      setHistory([])
    }
  }

  useEffect(() => {
    if (visible) {
      fetchHistory()
    }
  }, [visible])

  const getResultIcon = (type) => {
    const icons = {
      knowledge: '📚',
      memory: '🧠',
      project: '📁',
      task: '📋',
      log: '📝'
    }
    return icons[type] || '📄'
  }

  const getResultTitle = (item) => {
    const type = item.result_type || ''
    switch (type) {
      case 'knowledge':
        return item.title || t('advancedSearch.noTitle')
      case 'memory':
        return item.memory_key || t('advancedSearch.noMemoryKey')
      case 'project':
        return item.id || item.project_id || t('advancedSearch.unknownProject')
      case 'task':
        return item.name || item.task_name || t('advancedSearch.noTaskName')
      case 'log':
        return item.level ? `${t('advancedSearch.log')} - ${item.level}` : t('advancedSearch.log')
      default:
        return t('advancedSearch.unknownType')
    }
  }

  const getResultDescription = (item) => {
    const type = item.result_type || ''
    let content = ''
    switch (type) {
      case 'knowledge':
        content = item.content || ''
        break
      case 'memory':
        content = item.memory_value || ''
        break
      case 'project':
        content = item.requirement || ''
        break
      case 'task':
        content = item.description || ''
        break
      case 'log':
        content = item.message || ''
        break
      default:
        content = JSON.stringify(item).substring(0, 100)
    }
    return content.substring(0, 100)
  }

  return (
    <Modal
      title={
        <Space>
          <SearchOutlined />
          {t('advancedSearch.title')}
        </Space>
      }
      open={visible}
      onCancel={onClose}
      width={900}
      footer={null}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        {/* 搜索输入框 */}
        <Card size="small">
          <Space.Compact style={{ width: '100%' }}>
            <AutoComplete
              value={keyword}
              onChange={setKeyword}
              onSearch={fetchSuggestions}
              options={suggestions.map(s => ({ value: s }))}
              style={{ width: '70%' }}
              placeholder={t('advancedSearch.placeholder')}
              onSelect={(value) => {
                setKeyword(value)
                handleSearch()
              }}
            />
            <Select
              value={searchType}
              onChange={setSearchType}
              style={{ width: '15%' }}
            >
              <Option value="all">{t('advancedSearch.all')}</Option>
              <Option value="knowledge">{t('advancedSearch.knowledge')}</Option>
              <Option value="memory">{t('advancedSearch.memory')}</Option>
              <Option value="project">{t('advancedSearch.project')}</Option>
              <Option value="task">{t('advancedSearch.task')}</Option>
              <Option value="log">{t('advancedSearch.log')}</Option>
            </Select>
            <Button
              icon={<FilterOutlined />}
              onClick={() => setShowFilters(!showFilters)}
              type={showFilters ? 'primary' : 'default'}
            >
              {t('advancedSearch.filter')}
            </Button>
            <Button type="primary" onClick={handleSearch}>
              {t('advancedSearch.search')}
            </Button>
          </Space.Compact>

          {/* 筛选器 */}
          {showFilters && (
            <Space style={{ marginTop: 16 }} wrap>
              {searchType === 'all' || searchType === 'knowledge' ? (
                <Select
                  value={filters.category}
                  onChange={(value) => setFilters({ ...filters, category: value })}
                  placeholder={t('advancedSearch.category')}
                  style={{ width: 120 }}
                  allowClear
                >
                  <Option value="tech_doc">{t('advancedSearch.techDoc')}</Option>
                  <Option value="experience_summary">{t('advancedSearch.experience')}</Option>
                  <Option value="best_practice">{t('advancedSearch.bestPractice')}</Option>
                </Select>
              ) : null}
              {searchType === 'all' || searchType === 'memory' ? (
                <Select
                  value={filters.memory_type}
                  onChange={(value) => setFilters({ ...filters, memory_type: value })}
                  placeholder={t('advancedSearch.memoryType')}
                  style={{ width: 120 }}
                  allowClear
                >
                  <Option value="context">{t('advancedSearch.context')}</Option>
                  <Option value="experience">{t('advancedSearch.experience_')}</Option>
                  <Option value="decision">{t('advancedSearch.decision')}</Option>
                </Select>
              ) : null}
              {searchType === 'all' || searchType === 'project' ? (
                <>
                  <Select
                    value={filters.project_type}
                    onChange={(value) => setFilters({ ...filters, project_type: value })}
                    placeholder={t('advancedSearch.projectType')}
                    style={{ width: 120 }}
                    allowClear
                  >
                    <Option value="web">{t('advancedSearch.webApp')}</Option>
                    <Option value="mobile">{t('advancedSearch.mobileApp')}</Option>
                    <Option value="desktop">{t('advancedSearch.desktopApp')}</Option>
                  </Select>
                  <Select
                    value={filters.status}
                    onChange={(value) => setFilters({ ...filters, status: value })}
                    placeholder={t('advancedSearch.projectStatus')}
                    style={{ width: 120 }}
                    allowClear
                  >
                    <Option value="completed">{t('advancedSearch.completed')}</Option>
                    <Option value="in_progress">{t('advancedSearch.inProgress')}</Option>
                    <Option value="pending">{t('advancedSearch.pending')}</Option>
                  </Select>
                </>
              ) : null}
              {searchType === 'all' || searchType === 'log' ? (
                <Select
                  value={filters.log_type}
                  onChange={(value) => setFilters({ ...filters, log_type: value })}
                  placeholder={t('advancedSearch.logType')}
                  style={{ width: 120 }}
                  allowClear
                >
                  <Option value="info">{t('advancedSearch.info')}</Option>
                  <Option value="warning">{t('advancedSearch.warning')}</Option>
                  <Option value="error">{t('advancedSearch.error')}</Option>
                </Select>
              ) : null}
            </Space>
          )}
        </Card>

        {/* 搜索结果和历史 */}
        <Tabs
          defaultActiveKey="results"
          items={[
            {
              key: 'results',
              label: t('advancedSearch.searchResults').replace('{count}', results.length),
              children: (
                <List
                  loading={loading}
                  dataSource={results}
                  locale={{ emptyText: <Empty description={t('advancedSearch.noResults')} /> }}
                  renderItem={item => (
                    <List.Item>
                      <List.Item.Meta
                        avatar={<span style={{ fontSize: 24 }}>{getResultIcon(item.result_type)}</span>}
                        title={
                          <Space>
                            <span>{getResultTitle(item)}</span>
                            {item.result_type ? (
                              <Tag color="blue">{item.result_type}</Tag>
                            ) : (
                              <Tag color="gray">{t('advancedSearch.unknownType')}</Tag>
                            )}
                            {item.relevance && (
                              <Tag color="orange">{t('advancedSearch.relevance')}: {item.relevance}</Tag>
                            )}
                          </Space>
                        }
                        description={getResultDescription(item)}
                      />
                    </List.Item>
                  )}
                />
              )
            },
            {
              key: 'history',
              label: (
                <span>
                  <HistoryOutlined />
                  {t('advancedSearch.searchHistory')}
                </span>
              ),
              children: (
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Button
                    icon={<ClearOutlined />}
                    onClick={handleClearHistory}
                    size="small"
                  >
                    {t('advancedSearch.clearHistory')}
                  </Button>
                  <List
                    dataSource={history}
                    locale={{ emptyText: <Empty description={t('advancedSearch.noHistory')} /> }}
                    renderItem={item => (
                      <List.Item
                        onClick={() => {
                          setKeyword(item.keyword)
                          setSearchType(item.search_type)
                          handleSearch()
                        }}
                        style={{ cursor: 'pointer' }}
                      >
                        <List.Item.Meta
                          title={item.keyword}
                          description={
                            <Space>
                              <Tag>{item.search_type}</Tag>
                              <span>{t('advancedSearch.resultsCount').replace('{count}', item.result_count)}</span>
                              <span>{item.searched_at}</span>
                            </Space>
                          }
                        />
                      </List.Item>
                    )}
                  />
                </Space>
              )
            }
          ]}
        />
      </Space>
    </Modal>
  )
}

export default AdvancedSearch
