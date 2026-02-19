import React, { useState, useEffect } from 'react'
import { Layout, Drawer, Button, Space, Menu } from 'antd'
import {
  MenuOutlined,
  HomeOutlined,
  ProjectOutlined,
  BookOutlined,
  TeamOutlined,
  SearchOutlined,
  DashboardOutlined,
  SafetyOutlined,
  UserOutlined
} from '@ant-design/icons'

const { Header, Content, Sider } = Layout

const MobileLayout = ({ children, activeKey, onMenuSelect }) => {
  const [drawerVisible, setDrawerVisible] = useState(false)
  const [isMobile, setIsMobile] = useState(false)

  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth <= 768)
    }

    checkMobile()
    window.addEventListener('resize', checkMobile)

    return () => window.removeEventListener('resize', checkMobile)
  }, [])

  const menuItems = [
    {
      key: 'home',
      icon: <HomeOutlined />,
      label: '首页',
    },
    {
      key: 'projects',
      icon: <ProjectOutlined />,
      label: '项目',
    },
    {
      key: 'knowledge',
      icon: <BookOutlined />,
      label: '知识库',
    },
    {
      key: 'collaboration',
      icon: <TeamOutlined />,
      label: '协作',
    },
    {
      key: 'search',
      icon: <SearchOutlined />,
      label: '搜索',
    },
    {
      key: 'performance',
      icon: <DashboardOutlined />,
      label: '性能',
    },
    {
      key: 'security',
      icon: <SafetyOutlined />,
      label: '安全',
    },
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人中心',
    },
  ]

  const handleMenuClick = ({ key }) => {
    onMenuSelect(key)
    setDrawerVisible(false)
  }

  if (!isMobile) {
    return <>{children}</>
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ 
        background: '#001529',
        padding: '0 16px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <Space>
          <Button
            type="text"
            icon={<MenuOutlined style={{ color: 'white', fontSize: 20 }} />}
            onClick={() => setDrawerVisible(true)}
          />
          <span style={{ color: 'white', fontSize: 18, fontWeight: 'bold' }}>
            智能软件工厂
          </span>
        </Space>
      </Header>

      <Content style={{ padding: '16px' }}>
        {children}
      </Content>

      <Drawer
        title="菜单"
        placement="left"
        onClose={() => setDrawerVisible(false)}
        open={drawerVisible}
        width={250}
      >
        <Menu
          mode="inline"
          selectedKeys={[activeKey]}
          items={menuItems}
          onClick={handleMenuClick}
        />
      </Drawer>
    </Layout>
  )
}

export default MobileLayout
