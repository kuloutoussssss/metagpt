/**
 * 项目成果展示组件
 * 显示生成的文件列表和代码编辑器
 */
import React from 'react';
import { Card, Row, Col, Divider, Space, Dropdown, Button } from 'antd';
import { FileTextOutlined, FolderOutlined, MoreOutlined, ReloadOutlined } from '@ant-design/icons';
import Editor from '@monaco-editor/react';

const ArtifactBrowser = ({ 
  artifacts = {}, 
  outputPath = '', 
  selectedArtifact, 
  currentArtifactContent,
  onSelectArtifact,
  onRegenerate 
}) => {
  if (Object.keys(artifacts).length === 0) {
    return null;
  }

  return (
    <Card
      title={
        <Space>
          <FileTextOutlined />
          <span>项目成果</span>
          {outputPath && (
            <Tag icon={<FolderOutlined />} color="green">
              保存位置: {outputPath}
            </Tag>
          )}
        </Space>
      }
      style={{ marginTop: 24 }}
    >
      <Row gutter={[16, 16]}>
        {Object.entries(artifacts).map(([name]) => (
          <Col span={6} key={name}>
            <Card
              size="small"
              hoverable
              className="artifact-card"
              onClick={() => onSelectArtifact(name)}
              style={{
                border: selectedArtifact === name ? '2px solid #1890ff' : '1px solid #d9d9d9'
              }}
            >
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <FileTextOutlined style={{ fontSize: '24px', color: '#1890ff' }} />
                <Dropdown
                  menu={{
                    items: [
                      {
                        key: 'regenerate',
                        icon: <ReloadOutlined />,
                        label: '重新生成',
                        onClick: (e) => {
                          e.stopPropagation();
                          onRegenerate(name, 'basic');
                        }
                      }
                    ]
                  }}
                  trigger={['click']}
                  placement="bottomRight"
                >
                  <Button
                    type="text"
                    icon={<MoreOutlined />}
                    size="small"
                    onClick={(e) => e.stopPropagation()}
                    style={{ padding: 0 }}
                  />
                </Dropdown>
              </Space>
              <div style={{ fontWeight: 500, marginTop: 8 }}>{name}</div>
            </Card>
          </Col>
        ))}
      </Row>

      {selectedArtifact && (
        <div style={{ marginTop: 24 }}>
          <Divider>{selectedArtifact}</Divider>
          <div className="code-editor">
            <Editor
              height="400px"
              language={selectedArtifact.endsWith('.py') ? 'python' : 'markdown'}
              value={currentArtifactContent}
              theme="vs-dark"
              options={{
                readOnly: true,
                minimap: { enabled: false },
                fontSize: 14,
                lineNumbers: 'on',
              }}
            />
          </div>
        </div>
      )}
    </Card>
  );
};

export default ArtifactBrowser;
