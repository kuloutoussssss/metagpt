import React, { useState, useEffect } from 'react';
import { Table, Button, Card, Tag, Space, Modal, Tooltip, Popconfirm } from 'antd';
import { ReloadOutlined, DeleteOutlined, ClearOutlined, FileTextOutlined, ClockCircleOutlined } from '@ant-design/icons';
import cacheService from '../../services/cacheService';
import messageHelper from '../../utils/messageHelper';
import './index.less';

const CacheManager = () => {
  const [cacheList, setCacheList] = useState([]);
  const [loading, setLoading] = useState(false);
  const [statistics, setStatistics] = useState(null);

  // 加载缓存列表
  const loadCacheList = async () => {
    setLoading(true);
    try {
      const response = await cacheService.getList();
      setCacheList(response.cache_list || []);
    } catch (error) {
      messageHelper.error('加载缓存列表失败: ' + error.message, error);
    } finally {
      setLoading(false);
    }
  };

  // 加载缓存统计
  const loadStatistics = async () => {
    try {
      const stats = await cacheService.getStatistics();
      setStatistics(stats);
    } catch (error) {
      messageHelper.error('加载缓存统计失败: ' + error.message, error);
    }
  };

  // 删除单个缓存项
  const handleDelete = async (cacheKey) => {
    try {
      await cacheService.deleteItem(cacheKey);
      messageHelper.success('缓存项已删除');
      loadCacheList();
      loadStatistics();
    } catch (error) {
      messageHelper.error('删除缓存项失败: ' + error.message, error);
    }
  };

  // 清空所有缓存
  const handleClear = async () => {
    try {
      await cacheService.clear();
      messageHelper.success('缓存已清空');
      loadCacheList();
      loadStatistics();
    } catch (error) {
      messageHelper.error('清空缓存失败: ' + error.message, error);
    }
  };

  // 刷新
  const handleRefresh = () => {
    loadCacheList();
    loadStatistics();
  };

  useEffect(() => {
    loadCacheList();
    loadStatistics();
  }, []);

  // 表格列定义
  const columns = [
    {
      title: '缓存键',
      dataIndex: 'cache_key',
      key: 'cache_key',
      width: 200,
      ellipsis: true,
      render: (text) => (
        <Tooltip title={text}>
          <span>{text}</span>
        </Tooltip>
      )
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      width: 100,
      render: (type) => {
        const typeColors = {
          'user_stories': 'blue',
          'prd': 'green',
          'code': 'orange',
          'architecture': 'purple'
        };
        const color = typeColors[type] || 'default';
        return <Tag color={color}>{type}</Tag>;
      }
    },
    {
      title: '项目ID',
      dataIndex: 'project_id',
      key: 'project_id',
      width: 180,
      ellipsis: true
    },
    {
      title: 'Agent',
      dataIndex: 'agent',
      key: 'agent',
      width: 120
    },
    {
      title: '文件',
      dataIndex: 'file',
      key: 'file',
      width: 120,
      render: (file) => file ? <Tag icon={<FileTextOutlined />}>{file}</Tag> : '-'
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (time) => {
        if (!time) return '-';
        const date = new Date(time);
        return date.toLocaleString('zh-CN');
      }
    },
    {
      title: '过期时间',
      dataIndex: 'expires_at',
      key: 'expires_at',
      width: 180,
      render: (time) => {
        if (!time) return '-';
        const date = new Date(time);
        return date.toLocaleString('zh-CN');
      }
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Popconfirm
            title="确定要删除这个缓存项吗？"
            onConfirm={() => handleDelete(record.cache_key)}
            okText="确定"
            cancelText="取消"
          >
            <Button
              type="link"
              danger
              icon={<DeleteOutlined />}
              size="small"
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      )
    }
  ];

  return (
    <div className="cache-manager">
      <Card
        title={
          <Space>
            <span>缓存管理</span>
            <Button
              icon={<ReloadOutlined />}
              onClick={handleRefresh}
              loading={loading}
            >
              刷新
            </Button>
            <Popconfirm
              title="确定要清空所有缓存吗？"
              onConfirm={handleClear}
              okText="确定"
              cancelText="取消"
            >
              <Button
                danger
                icon={<ClearOutlined />}
              >
                清空缓存
              </Button>
            </Popconfirm>
          </Space>
        }
        extra={
          statistics && (
            <Space>
              <Tag icon={<ClockCircleOutlined />}>
                总数: {statistics.total_entries}
              </Tag>
              <Tag color="green">
                活跃: {statistics.active_entries}
              </Tag>
              <Tag color="orange">
                过期: {statistics.expired_entries}
              </Tag>
            </Space>
          )
        }
      >
        <Table
          columns={columns}
          dataSource={cacheList}
          rowKey="cache_key"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条记录`
          }}
          scroll={{ x: 1200 }}
        />
      </Card>
    </div>
  );
};

export default CacheManager;
