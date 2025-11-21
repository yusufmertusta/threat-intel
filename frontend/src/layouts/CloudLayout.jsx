import React, { useState } from 'react';
import { Layout, Menu, Avatar, Dropdown } from 'antd';
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import {
    DashboardOutlined,
    UnorderedListOutlined,
    UserOutlined,
    LogoutOutlined,
    DatabaseOutlined,
    WarningOutlined,
    CloudServerOutlined,
} from '@ant-design/icons';
import CloudDashboard from '../pages/Cloud/Dashboard';
import CloudCustomLists from '../pages/Cloud/CustomLists';
import CloudAdminPanel from '../pages/Cloud/AdminPanel';

const { Header, Sider, Content } = Layout;

const CloudLayout = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const [collapsed, setCollapsed] = useState(false);

    const menuItems = [
        {
            key: '/cloud/dashboard',
            icon: <DashboardOutlined />,
            label: 'Dashboard',
        },
        {
            key: '/cloud/custom-lists',
            icon: <UnorderedListOutlined />,
            label: 'Custom Lists',
        },
        {
            key: '/cloud/admin',
            icon: <WarningOutlined />,
            label: 'Admin Panel',
        },
    ];

    const userMenuItems = [
        {
            key: 'onprem',
            icon: <DatabaseOutlined />,
            label: 'Switch to On-Prem',
            onClick: () => navigate('/onprem'),
        },
        {
            type: 'divider',
        },
        {
            key: 'logout',
            icon: <LogoutOutlined />,
            label: 'Logout',
            onClick: () => console.log('Logout'),
        },
    ];

    return (
        <Layout style={{ minHeight: '100vh' }}>
            <Sider
                collapsible
                collapsed={collapsed}
                onCollapse={setCollapsed}
                style={{
                    background: '#001529',
                    position: 'fixed',
                    left: 0,
                    top: 0,
                    bottom: 0,
                    zIndex: 1000,
                }}
            >
                <div
                    style={{
                        height: 64,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#fff',
                        fontSize: collapsed ? 14 : 18,
                        fontWeight: 700,
                        borderBottom: '1px solid rgba(255,255,255,0.1)',
                    }}
                >
                    <CloudServerOutlined style={{ marginRight: collapsed ? 0 : 8 }} />
                    {!collapsed && 'Cloud'}
                </div>
                <Menu
                    theme="dark"
                    mode="inline"
                    selectedKeys={[location.pathname]}
                    items={menuItems}
                    onClick={({ key }) => navigate(key)}
                    style={{ marginTop: 16 }}
                />
            </Sider>
            <Layout style={{ marginLeft: collapsed ? 80 : 200, transition: 'all 0.2s' }}>
                <Header
                    style={{
                        background: '#fff',
                        padding: '0 24px',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                        position: 'sticky',
                        top: 0,
                        zIndex: 999,
                    }}
                >
                    <div style={{ fontSize: 20, fontWeight: 600, color: '#262626' }}>
                        Cloud Threat Intelligence Hub
                    </div>
                    <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
                        <div style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8 }}>
                            <span style={{ fontWeight: 500 }}>Cloud Admin</span>
                            <Avatar icon={<UserOutlined />} style={{ background: '#722ed1' }} />
                        </div>
                    </Dropdown>
                </Header>
                <Content style={{ margin: '24px', minHeight: 280 }}>
                    <Routes>
                        <Route path="/" element={<CloudDashboard />} />
                        <Route path="/dashboard" element={<CloudDashboard />} />
                        <Route path="/custom-lists" element={<CloudCustomLists />} />
                        <Route path="/admin" element={<CloudAdminPanel />} />
                    </Routes>
                </Content>
            </Layout>
        </Layout>
    );
};

export default CloudLayout;
