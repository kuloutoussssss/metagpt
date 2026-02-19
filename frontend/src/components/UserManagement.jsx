import React, { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, Space, Tag, Popconfirm, Card, Typography, Radio } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, UserOutlined, LockOutlined } from '@ant-design/icons';
import axios from 'axios';
import { useI18n } from '../contexts/I18nContext';
import messageHelper from '../utils/messageHelper';

const { Title, Text } = Typography;

const UserManagement = () => {
  const { t } = useI18n();
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [passwordModalVisible, setPasswordModalVisible] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [form] = Form.useForm();
  const [passwordForm] = Form.useForm();
  const [hasPermission, setHasPermission] = useState(true);

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/auth/users');
      setUsers(response.data);
      setHasPermission(true);
    } catch (error) {
      if (error.response?.status === 403) {
        setHasPermission(false);
      } else {
        console.error('Failed to fetch user list:', error);
        messageHelper.error(error.response?.data?.detail || t('user.fetchUsersFailed'), error);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const checkPermission = async () => {
      try {
        await axios.get('/api/auth/users');
        setHasPermission(true);
        fetchUsers();
      } catch (error) {
        if (error.response?.status === 403) {
          setHasPermission(false);
        }
      }
    };
    checkPermission();
  }, [t]);

  const handleSubmit = async (values) => {
    try {
      if (editingUser) {
        await axios.put(`/api/auth/users/${editingUser.id}`, values);
        messageHelper.success(t('user.userUpdated'));
      } else {
        await axios.post('/api/auth/users', values);
        messageHelper.success(t('user.userCreated'));
      }
      setModalVisible(false);
      form.resetFields();
      setEditingUser(null);
      fetchUsers();
    } catch (error) {
      console.error('Operation failed:', error);
      messageHelper.error(error.response?.data?.detail || t('user.operationFailed'), error);
    }
  };

  const handleDelete = async (userId) => {
    try {
      await axios.delete(`/api/auth/users/${userId}`);
      messageHelper.success(t('user.userDeleted'));
      fetchUsers();
    } catch (error) {
      console.error('Failed to delete user:', error);
      messageHelper.error(error.response?.data?.detail || t('user.deleteUserFailed'), error);
    }
  };

  const handleChangePassword = async (values) => {
    try {
      await axios.post('/api/auth/change-password', values);
      messageHelper.success(t('user.passwordChanged'));
      setPasswordModalVisible(false);
      passwordForm.resetFields();
    } catch (error) {
      console.error('Failed to change password:', error);
      messageHelper.error(error.response?.data?.detail || t('user.changePasswordFailed'));
    }
  };

  const handleEdit = (user) => {
    setEditingUser(user);
    form.setFieldsValue({
      username: user.username,
      email: user.email,
      is_active: user.is_active,
      is_admin: user.is_admin
    });
    setModalVisible(true);
  };

  const handleChangePasswordModal = (user) => {
    setEditingUser(user);
    passwordForm.resetFields();
    setPasswordModalVisible(true);
  };

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: t('user.username'),
      dataIndex: 'username',
      key: 'username',
      render: (text) => <Space><UserOutlined />{text}</Space>,
    },
    {
      title: t('user.email'),
      dataIndex: 'email',
      key: 'email',
      render: (text) => text || '-',
    },
    {
      title: t('user.role'),
      key: 'role',
      render: (_, record) => (
        <Space>
          {record.is_admin && <Tag color="red">{t('user.admin')}</Tag>}
          {!record.is_admin && <Tag color="blue">{t('user.user')}</Tag>}
        </Space>
      ),
    },
    {
      title: t('user.status'),
      key: 'status',
      render: (_, record) => (
        <Tag color={record.is_active ? 'success' : 'default'}>
          {record.is_active ? t('user.active') : t('user.inactive')}
        </Tag>
      ),
    },
    {
      title: t('user.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      render: (text) => new Date(text).toLocaleString(),
    },
    {
      title: t('user.lastLogin'),
      dataIndex: 'last_login_at',
      key: 'last_login_at',
      render: (text) => text ? new Date(text).toLocaleString() : '-',
    },
    {
      title: t('user.actions'),
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            size="small"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
          >
            {t('common.edit')}
          </Button>
          <Button
            type="link"
            size="small"
            icon={<LockOutlined />}
            onClick={() => handleChangePasswordModal(record)}
          >
            {t('user.changePassword')}
          </Button>
          <Popconfirm
            title={t('user.deleteConfirm')}
            description={t('user.deleteConfirmDesc')}
            onConfirm={() => handleDelete(record.id)}
            okText={t('common.confirm')}
            cancelText={t('common.cancel')}
          >
            <Button
              type="link"
              size="small"
              danger
              icon={<DeleteOutlined />}
            >
              {t('common.delete')}
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <Card>
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        {!hasPermission ? (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <UserOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />
            <div style={{ marginTop: '16px' }}>
              <Text type="secondary">{t('user.adminPermissionRequired')}</Text>
            </div>
          </div>
        ) : (
          <>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Title level={4} style={{ margin: 0 }}>{t('user.title')}</Title>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => {
                  setEditingUser(null);
                  form.resetFields();
                  setModalVisible(true);
                }}
              >
                {t('user.createUser')}
              </Button>
            </div>

        <Table
          columns={columns}
          dataSource={users}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showTotal: (total) => t('user.totalUsers', { total }),
          }}
        />
          </>
        )}

        <Modal
          title={editingUser ? t('user.editUser') : t('user.createUser')}
          open={modalVisible}
          onCancel={() => {
            setModalVisible(false);
            form.resetFields();
            setEditingUser(null);
          }}
          footer={null}
        >
          <Form
            form={form}
            layout="vertical"
            onFinish={handleSubmit}
          >
            <Form.Item
              name="username"
              label={t('user.username')}
              rules={[
                { required: true, message: t('user.usernameRequired') },
                { min: 3, message: t('user.usernameMinLength') },
                { max: 50, message: t('user.usernameMaxLength') }
              ]}
            >
              <Input placeholder={t('user.usernamePlaceholder')} />
            </Form.Item>

            {!editingUser && (
              <Form.Item
                name="password"
                label={t('user.password')}
                rules={[
                  { required: true, message: t('user.passwordRequired') },
                  { min: 6, message: t('user.passwordMinLength') }
                ]}
              >
                <Input.Password placeholder={t('user.passwordPlaceholder')} />
              </Form.Item>
            )}

            <Form.Item
              name="email"
              label={t('user.email')}
              rules={[
                { type: 'email', message: t('user.emailInvalid') }
              ]}
            >
              <Input placeholder={t('user.emailPlaceholder')} />
            </Form.Item>

            <Form.Item
              name="is_admin"
              label={t('user.role')}
              initialValue={false}
            >
              <Radio.Group>
                <Radio value={false}>
                  <Tag color="blue">{t('user.user')}</Tag>
                </Radio>
                <Radio value={true}>
                  <Tag color="red">{t('user.admin')}</Tag>
                </Radio>
              </Radio.Group>
            </Form.Item>

            <Form.Item>
              <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
                <Button onClick={() => {
                  setModalVisible(false);
                  form.resetFields();
                  setEditingUser(null);
                }}>
                  {t('common.cancel')}
                </Button>
                <Button type="primary" htmlType="submit">
                  {editingUser ? t('common.update') : t('common.create')}
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Modal>

        <Modal
          title={t('user.changePassword')}
          open={passwordModalVisible}
          onCancel={() => {
            setPasswordModalVisible(false);
            passwordForm.resetFields();
            setEditingUser(null);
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
              label={t('user.oldPassword')}
              rules={[{ required: true, message: t('user.oldPasswordRequired') }]}
            >
              <Input.Password placeholder={t('user.oldPasswordPlaceholder')} />
            </Form.Item>

            <Form.Item
              name="new_password"
              label={t('user.newPassword')}
              rules={[
                { required: true, message: t('user.newPasswordRequired') },
                { min: 6, message: t('user.passwordMinLength') }
              ]}
            >
              <Input.Password placeholder={t('user.newPasswordPlaceholder')} />
            </Form.Item>

            <Form.Item>
              <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
                <Button onClick={() => {
                  setPasswordModalVisible(false);
                  passwordForm.resetFields();
                  setEditingUser(null);
                }}>
                  {t('common.cancel')}
                </Button>
                <Button type="primary" htmlType="submit">
                  {t('common.update')}
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Modal>
      </Space>
    </Card>
  );
};

export default UserManagement;
