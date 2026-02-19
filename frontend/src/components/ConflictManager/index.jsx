/**
 * 冲突管理器组件
 * 检测、显示和解决 Agent 之间的冲突
 */
import React, { useState, useCallback } from 'react';
import { Card, Alert, Tag, Space, Button, Select, Modal, List, Collapse } from 'antd';
import {
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  WarningOutlined,
  CloseCircleOutlined
} from '@ant-design/icons';
import axios from 'axios';

const { Option } = Select;
const { Panel } = Collapse;

const ConflictManager = ({ projectId }) => {
  const [conflicts, setConflicts] = useState([]);
  const [resolutions, setResolutions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedStrategy, setSelectedStrategy] = useState('highest_priority');
  const [showDetails, setShowDetails] = useState(false);

  // 获取解决策略
  const strategies = {
    highest_priority: {
      name: '最高优先级',
      icon: <CheckCircleOutlined />,
      color: 'green'
    },
    merge: {
      name: '合并',
      icon: <ExclamationCircleOutlined />,
      color: 'blue'
    },
    human_intervention: {
      name: '人工干预',
      icon: <WarningOutlined />,
      color: 'orange'
    }
  };

  // 模拟检测冲突
  const detectConflicts = useCallback(async () => {
    setLoading(true);
    try {
      // 模拟数据 - 实际应该调用 API
      const mockConflicts = [
        {
          type: 'tech_stack',
          agent1: '李华',
          agent2: '王伟',
          issue: '后端语言冲突: Python vs Node.js',
          severity: 'high',
          details: {
            agent1_stack: ['Python', 'FastAPI', 'React'],
            agent2_stack: ['Node.js', 'Express', 'Vue'],
            backend_lang1: 'Python',
            backend_lang2: 'Node.js'
          },
          timestamp: Date.now()
        },
        {
          type: 'api_design',
          agent1: '李华',
          agent2: '王伟',
          issue: 'API 端点冲突: POST /api/users',
          severity: 'medium',
          details: {
            endpoint: 'POST /api/users',
            conflicting_definitions: [
              {
                agent: '李华',
                endpoint: {
                  path: '/api/users',
                  method: 'POST',
                  response: { id: 1, name: 'User1' }
                }
              },
              {
                agent: '王伟',
                endpoint: {
                  path: '/api/users',
                  method: 'POST',
                  response: { userId: 1, userName: 'User1' }
                }
              }
            ]
          },
          timestamp: Date.now()
        }
      ];

      setConflicts(mockConflicts);
    } catch (error) {
      console.error('检测冲突失败:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  // 解决冲突
  const resolveConflicts = useCallback(async () => {
    setLoading(true);
    try {
      // 模拟解决 - 实际应该调用 API
      const mockResolutions = conflicts.map(conflict => ({
        conflict_type: conflict.type,
        strategy: selectedStrategy,
        resolution: {
          accepted: conflict.details.agent1_stack || {},
          reason: `${selectedStrategy} 策略`
        },
        explanation: `使用 ${strategies[selectedStrategy]?.name} 策略解决`,
        resolved_by: 'system'
      }));

      setResolutions(mockResolutions);
    } catch (error) {
      console.error('解决冲突失败:', error);
    } finally {
      setLoading(false);
    }
  }, [conflicts, selectedStrategy, strategies]);

  // 获取严重程度图标和颜色
  const getSeverityInfo = (severity) => {
    const info = {
      low: { icon: <CheckCircleOutlined />, color: 'green', text: '低' },
      medium: { icon: <WarningOutlined />, color: 'orange', text: '中' },
      high: { icon: <ExclamationCircleOutlined />, color: 'red', text: '高' },
      critical: { icon: <CloseCircleOutlined />, color: 'purple', text: '严重' }
    };
    return info[severity] || info.low;
  };

  // 获取冲突类型名称
  const getConflictTypeName = (type) => {
    const names = {
      tech_stack: '技术栈冲突',
      architecture: '架构设计冲突',
      api_design: 'API 设计冲突',
      code_style: '代码风格冲突',
      requirement: '需求理解冲突',
      data_structure: '数据结构冲突'
    };
    return names[type] || type;
  };

  return (
    <Card title="冲突管理" extra={
      <Space>
        <Button onClick={detectConflicts} loading={loading}>
          检测冲突
        </Button>
        <Button
          type="primary"
          onClick={resolveConflicts}
          loading={loading}
          disabled={conflicts.length === 0}
        >
          解决冲突
        </Button>
      </Space>
    }>
      {/* 策略选择 */}
      <div style={{ marginBottom: 16 }}>
        <Space>
          <span>解决策略:</span>
          <Select
            value={selectedStrategy}
            onChange={setSelectedStrategy}
            style={{ width: 200 }}
          >
            <Option value="highest_priority">最高优先级</Option>
            <Option value="merge">合并</Option>
            <Option value="human_intervention">人工干预</Option>
          </Select>
        </Space>
      </div>

      {/* 冲突列表 */}
      {conflicts.length === 0 ? (
        <Alert
          message="未检测到冲突"
          description="所有 Agent 的决策一致"
          type="success"
          showIcon
        />
      ) : (
        <Collapse>
          {conflicts.map((conflict, index) => {
            const severityInfo = getSeverityInfo(conflict.severity);
            return (
              <Panel
                key={index}
                header={
                  <Space>
                    <Tag color={severityInfo.color}>
                      {severityInfo.icon} {severityInfo.text}
                    </Tag>
                    <span>{conflict.issue}</span>
                    <span style={{ color: '#999' }}>
                      {conflict.agent1} ↔ {conflict.agent2}
                    </span>
                  </Space>
                }
              >
                <Space direction="vertical" style={{ width: '100%' }}>
                  <div>
                    <strong>类型:</strong> {getConflictTypeName(conflict.type)}
                  </div>
                  <div>
                    <strong>涉及 Agent:</strong> {conflict.agent1}, {conflict.agent2}
                  </div>
                  <div>
                    <strong>详细信息:</strong>
                    <pre style={{
                      background: '#f5f5f5',
                      padding: 12,
                      borderRadius: 4,
                      marginTop: 8
                    }}>
                      {JSON.stringify(conflict.details, null, 2)}
                    </pre>
                  </div>
                  {resolutions[index] && (
                    <Alert
                      message="已解决"
                      description={resolutions[index].explanation}
                      type="success"
                      showIcon
                    />
                  )}
                </Space>
              </Panel>
            );
          })}
        </Collapse>
      )}

      {/* 解决方案摘要 */}
      {resolutions.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <Alert
            message={`已解决 ${resolutions.length} 个冲突`}
            type="success"
            showIcon
          />
        </div>
      )}
    </Card>
  );
};

export default ConflictManager;
