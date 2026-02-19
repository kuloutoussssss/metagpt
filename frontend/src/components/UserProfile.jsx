import React, { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Space, Typography, Descriptions, Modal } from 'antd';
import { UserOutlined, LockOutlined, EditOutlined } from '@ant-design/icons';
import axios from 'axios';
import { useI18n } from '../contexts/I18nContext';
import messageHelper from '../utils/messageHelper';

const { Title, Text } = Typography;

const UserProfile = ({ username, onLogout }) => {
  const { t } = useI18n();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [passwordModalVisible, setPasswordModalVisible] = useState(false);
  const [form] = Form.useForm();
  const [passwordForm] = Form.useForm();

  // 获取当前用户信息
  const fetchUserProfile = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/auth/me');
      setUser(response.data);
      // Only set form values if edit mode is active (form is rendered)
      if (editMode) {
        form.setFieldsValue({
          username: response.data.username,
          email: response.data.email
        });
      }
    } catch (error) {
      console.error('获取用户信息失败:', error);
      messageHelper.error(error.response?.data?.detail || t('profile.fetchFailed'), error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUserProfile();
  }, []);

  // 更新用户信息
  const handleUpdateProfile = async (values) => {
    try {
      await axios.put(`/api/auth/users/${user.id}`, values);
      messageHelper.success(t('profile.updateSuccess'));
      setEditMode(false);
      fetchUserProfile();
    } catch (error) {
      console.error('更新用户信息失败:', error);
      messageHelper.error(error.response?.data?.detail || t('profile.updateFailed'), error);
    }
  };

  // 修改密码
  const handleChangePassword = async (values) => {
    try {
      await axios.post('/api/auth/change-password', values);
      messageHelper.success(t('profile.changePasswordSuccess'));
      setPasswordModalVisible(false);
      passwordForm.resetFields();
      onLogout();
    } catch (error) {
      console.error('修改密码失败:', error);
      messageHelper.error(error.response?.data?.detail || t('profile.changePasswordFailed'), error);
    }
  };

  if (!user) {
    return null;
  }

  return (
    <Space direction="vertical" style={{ width: '100%' }} size="large">
      <Card>
        <Space direction="vertical" style={{ width: '100%' }} size="large">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Title level={4} style={{ margin: 0 }}>
              <Space>
                <UserOutlined />
                {t('profile.title')}
              </Space>
            </Title>
            {!editMode && (
              <Button
                type="primary"
                icon={<EditOutlined />}
                onClick={() => setEditMode(true)}
              >
                {t('profile.editProfile')}
              </Button>
            )}
          </div>

          {editMode ? (
            <Form
              form={form}
              layout="vertical"
              onFinish={handleUpdateProfile}
            >
              <Form.Item
                name="username"
                label={t('profile.username')}
                rules={[
                  { required: true, message: t('profile.usernameRequired') },
                  { min: 3, message: t('profile.usernameMinLength') },
                  { max: 50, message: t('profile.usernameMaxLength') }
                ]}
              >
                <Input placeholder={t('profile.usernamePlaceholder')} />
              </Form.Item>

              <Form.Item
                name="email"
                label={t('profile.email')}
                rules={[
                  { type: 'email', message: t('profile.emailInvalid') }
                ]}
              >
                <Input placeholder={t('profile.emailPlaceholder')} />
              </Form.Item>

              <Form.Item>
                <Space>
                  <Button type="primary" htmlType="submit">
                    {t('profile.save')}
                  </Button>
                  <Button onClick={() => {
                    setEditMode(false);
                    form.resetFields();
                    form.setFieldsValue({
                      username: user.username,
                      email: user.email
                    });
                  }}>
                    {t('profile.cancel')}
                  </Button>
                </Space>
              </Form.Item>
            </Form>
          ) : (
            <Descriptions column={1} bordered>
              <Descriptions.Item label={t('profile.username')}>
                <Space>
                  <UserOutlined />
                  {user.username}
                </Space>
              </Descriptions.Item>
              <Descriptions.Item label={t('profile.email')}>
                {user.email || '-'}
              </Descriptions.Item>
              <Descriptions.Item label={t('profile.role')}>
                {user.is_admin ? (
                  <span style={{ color: '#ff4d4f' }}>{t('profile.admin')}</span>
                ) : (
                  <span style={{ color: '#1890ff' }}>{t('profile.user')}</span>
                )}
              </Descriptions.Item>
              <Descriptions.Item label={t('profile.status')}>
                {user.is_active ? (
                  <span style={{ color: '#52c41a' }}>{t('profile.active')}</span>
                ) : (
                  <span style={{ color: '#8c8c8c' }}>{t('profile.inactive')}</span>
                )}
              </Descriptions.Item>
              <Descriptions.Item label={t('profile.registerTime')}>
                {new Date(user.created_at).toLocaleString('zh-CN')}
              </Descriptions.Item>
              <Descriptions.Item label={t('profile.lastLogin')}>
                {user.last_login_at ? new Date(user.last_login_at).toLocaleString('zh-CN') : '-'}
              </Descriptions.Item>
            </Descriptions>
          )}

          <Button
            type="default"
            icon={<LockOutlined />}
            onClick={() => setPasswordModalVisible(true)}
          >
            {t('profile.changePassword')}
          </Button>
        </Space>
      </Card>

      {/* 修改密码模态框 */}
      <Modal
        title={t('profile.changePassword')}
        open={passwordModalVisible}
        onCancel={() => {
          setPasswordModalVisible(false);
          passwordForm.resetFields();
        }}
        footer={null}
      >
        <Form
          form={passwordForm}
          layout="vertical"
          onFinish={handleChangePassword}
        >
          <Form.Item
            name="old_password"
            label={t('profile.oldPassword')}
            rules={[{ required: true, message: t('profile.oldPasswordPlaceholder') }]}
          >
            <Input.Password placeholder={t('profile.oldPasswordPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="new_password"
            label={t('profile.newPassword')}
            rules={[
              { required: true, message: t('profile.passwordRequired') },
              { min: 6, message: t('profile.passwordMinLength') }
            ]}
          >
            <Input.Password placeholder={t('profile.newPasswordPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="confirm_password"
            label={t('profile.confirmPassword')}
            dependencies={['new_password']}
            rules={[
              { required: true, message: t('profile.confirmPasswordPlaceholder') },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('new_password') === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error(t('profile.passwordMismatch')));
                },
              }),
            ]}
          >
            <Input.Password placeholder={t('profile.confirmPasswordPlaceholder')} />
          </Form.Item>

          <Form.Item>
            <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
              <Button onClick={() => {
                setPasswordModalVisible(false);
                passwordForm.resetFields();
              }}>
                {t('profile.cancel')}
              </Button>
              <Button type="primary" htmlType="submit">
                {t('profile.save')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </Space>
  );
};

export default UserProfile;
