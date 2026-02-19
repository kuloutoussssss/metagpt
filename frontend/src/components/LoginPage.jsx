import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Typography } from 'antd';
import { UserOutlined, LockOutlined, RocketOutlined } from '@ant-design/icons';
import axios from 'axios';
import messageHelper from '../utils/messageHelper';
import './LoginPage.css';

const { Title, Paragraph, Text: AntText } = Typography;

const LoginPage = ({ onLogin }) => {
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (values) => {
    setLoading(true);
    try {
      const response = await axios.post('/api/auth/login', {
        username: values.username,
        password: values.password
      });
      const { access_token } = response.data;
      
      localStorage.setItem('auth_token', access_token);
      localStorage.setItem('username', values.username);
      
      // 设置 axios 默认请求头
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      messageHelper.success('登录成功！');
      onLogin(values.username, access_token);
    } catch (error) {
      console.error('登录失败:', error);
      messageHelper.error(error.response?.data?.detail || '登录失败，请检查用户名和密码', error);
    } finally {
      setLoading(false);
    }
  };

  // 检查是否已登录
  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    const username = localStorage.getItem('username');
    if (token && username) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      onLogin(username, token);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="login-page">
      <div className="login-container">
        <Card className="login-card">
          <div className="login-header">
            <RocketOutlined className="login-icon" />
            <Title level={2}>智能软件工厂</Title>
            <Paragraph type="secondary">管理员登录</Paragraph>
          </div>

          <Form
            name="login"
            onFinish={handleSubmit}
            autoComplete="off"
            size="large"
          >
            <Form.Item
              name="username"
              rules={[
                { required: true, message: '请输入用户名' },
                { type: 'string' }
              ]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用户名"
              />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[
                { required: true, message: '请输入密码' },
                { type: 'string' }
              ]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密码"
              />
            </Form.Item>

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                block
                size="large"
              >
                登录
              </Button>
            </Form.Item>

            <div className="login-tips">
              <Paragraph type="secondary" style={{ fontSize: '12px', textAlign: 'center' }}>
                💡 默认用户名：<AntText code>admin</AntText> 密码：<AntText code>admin123</AntText>
              </Paragraph>
            </div>
          </Form>
        </Card>
      </div>
    </div>
  );
};

export default LoginPage;
