import React, { useEffect, useState } from 'react';
import { Row, Col, Card, Table, Tag, Space, message } from 'antd';
import {
    FileTextOutlined,
    BugOutlined,
    GlobalOutlined,
    CheckCircleOutlined,
    CloseCircleOutlined,
    CloudDownloadOutlined,
} from '@ant-design/icons';
import StatCard from '../../components/StatCard';
import AlertCard from '../../components/AlertCard';
import SeverityChart from '../../components/charts/SeverityChart';
import AttackTypeChart from '../../components/charts/AttackTypeChart';
import CountryChart from '../../components/charts/CountryChart';
import LogVolumeChart from '../../components/charts/LogVolumeChart';
import { OnPremService } from '../../services/api';

const OnPremDashboard = () => {
    const [loading, setLoading] = useState(true);
    const [stats, setStats] = useState({
        total_logs: 0,
        logs_24h: 0,
        threats_detected: 0,
        unique_countries: 0,
        last_cloud_sync: null
    });
    const [severityData, setSeverityData] = useState([]);
    const [attackTypeData, setAttackTypeData] = useState([]);
    const [countryData, setCountryData] = useState([]);
    const [logVolumeData, setLogVolumeData] = useState([]);
    const [topAttacks, setTopAttacks] = useState([]);

    const [alerts, setAlerts] = useState([
        {
            id: 1,
            type: 'warning',
            message: 'No logs from Firewall-02',
            description: 'No logs received from Firewall-02 in the last 30 minutes',
        },
    ]);

    const integratedDevices = [
        { key: '1', name: 'Palo Alto Firewall-01', ip: '10.0.1.100', status: 'online', logs: 1250 },
        { key: '2', name: 'Palo Alto Firewall-02', ip: '10.0.1.101', status: 'offline', logs: 0 },
        { key: '3', name: 'Fortinet FortiGate-01', ip: '10.0.1.102', status: 'online', logs: 980 },
        { key: '4', name: 'Cisco ASA-01', ip: '10.0.1.103', status: 'online', logs: 756 },
    ];

    useEffect(() => {
        const fetchData = async () => {
            try {
                setLoading(true);
                const [
                    statsData,
                    severity,
                    attackType,
                    country,
                    logVolume,
                    attacks
                ] = await Promise.all([
                    OnPremService.getStats(),
                    OnPremService.getChartData('severity'),
                    OnPremService.getChartData('attack_type'),
                    OnPremService.getChartData('country'),
                    OnPremService.getChartData('log_volume'),
                    OnPremService.getTopAttacks()
                ]);

                setStats(statsData);
                setSeverityData(severity);
                setAttackTypeData(attackType);
                setCountryData(country);
                setLogVolumeData(logVolume);
                setTopAttacks(attacks.map((a, i) => ({ ...a, key: i })));
            } catch (error) {
                console.error("Failed to fetch dashboard data", error);
                message.error("Failed to load dashboard data. Is backend running?");
            } finally {
                setLoading(false);
            }
        };

        fetchData();
        // Poll every 30 seconds
        const interval = setInterval(fetchData, 30000);
        return () => clearInterval(interval);
    }, []);

    const deviceColumns = [
        { title: 'Device Name', dataIndex: 'name', key: 'name' },
        { title: 'IP Address', dataIndex: 'ip', key: 'ip' },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status) => (
                <Tag color={status === 'online' ? 'success' : 'error'} icon={status === 'online' ? <CheckCircleOutlined /> : <CloseCircleOutlined />}>
                    {status.toUpperCase()}
                </Tag>
            ),
        },
        { title: 'Logs/Hour', dataIndex: 'logs', key: 'logs' },
    ];

    const attackColumns = [
        { title: 'Rank', key: 'rank', render: (_, __, index) => index + 1 },
        { title: 'Attack ID', dataIndex: 'attackId', key: 'attackId' },
        { title: 'Name', dataIndex: 'name', key: 'name' },
        { title: 'Count', dataIndex: 'count', key: 'count', sorter: (a, b) => b.count - a.count },
    ];

    return (
        <div className="fade-in">
            {/* Alerts Section */}
            <div style={{ marginBottom: 24 }}>
                {alerts.map((alert) => (
                    <AlertCard
                        key={alert.id}
                        type={alert.type}
                        message={alert.message}
                        description={alert.description}
                        onClose={() => setAlerts(alerts.filter((a) => a.id !== alert.id))}
                    />
                ))}
            </div>

            {/* Statistics Cards */}
            <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Total Logs"
                        value={stats.total_logs}
                        icon={<FileTextOutlined />}
                        trend="up"
                        trendValue={`+${stats.logs_24h} last 24h`}
                        color="#1890ff"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Threats Detected"
                        value={stats.threats_detected}
                        icon={<BugOutlined />}
                        color="#ff4d4f"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Unique Countries"
                        value={stats.unique_countries}
                        icon={<GlobalOutlined />}
                        color="#52c41a"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Cloud Sync"
                        value={stats.last_cloud_sync ? new Date(stats.last_cloud_sync).toLocaleTimeString() : "Never"}
                        icon={<CloudDownloadOutlined />}
                        color="#722ed1"
                    />
                </Col>
            </Row>

            {/* Integrated Devices */}
            <Card
                title="Integrated Security Devices"
                className="fade-in"
                bordered={false}
                style={{ marginBottom: 24 }}
            >
                <Table
                    columns={deviceColumns}
                    dataSource={integratedDevices}
                    pagination={false}
                    size="middle"
                />
            </Card>

            {/* Server Status */}
            <Card
                title="Server Status & EDL Publishing"
                className="fade-in"
                bordered={false}
                style={{ marginBottom: 24 }}
            >
                <Row gutter={[16, 16]}>
                    <Col span={12}>
                        <div>
                            <strong>EDL Publishing:</strong>{' '}
                            <Tag color="success" icon={<CheckCircleOutlined />}>
                                ACTIVE
                            </Tag>
                        </div>
                        <div style={{ marginTop: 8 }}>
                            <strong>Publish Paths:</strong>
                            <ul style={{ marginTop: 4, paddingLeft: 20 }}>
                                <li>{import.meta.env.VITE_ONPREM_API_URL || 'http://localhost:9000'}/txt/iplist.txt</li>
                                <li>{import.meta.env.VITE_ONPREM_API_URL || 'http://localhost:9000'}/txt/domainlist.txt</li>
                                <li>{import.meta.env.VITE_ONPREM_API_URL || 'http://localhost:9000'}/txt/usomip.txt</li>
                            </ul>
                        </div>
                    </Col>
                    <Col span={12}>
                        <div>
                            <strong>Last Cloud Download:</strong> {stats.last_cloud_sync ? new Date(stats.last_cloud_sync).toLocaleString() : "Pending"}
                        </div>
                        <div style={{ marginTop: 8 }}>
                            <strong>Download Status:</strong>{' '}
                            <Tag color="success">SUCCESS</Tag>
                        </div>
                    </Col>
                </Row>
            </Card>

            {/* Charts */}
            <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                <Col xs={24} md={12}>
                    <AttackTypeChart data={attackTypeData} />
                </Col>
                <Col xs={24} md={12}>
                    <CountryChart data={countryData} />
                </Col>
                <Col xs={24} md={12}>
                    <SeverityChart data={severityData} />
                </Col>
                <Col xs={24} md={12}>
                    <LogVolumeChart data={logVolumeData} />
                </Col>
            </Row>

            {/* Top 5 Attacks */}
            <Card
                title="Top 5 Attack IDs/Names"
                className="fade-in"
                bordered={false}
            >
                <Table
                    columns={attackColumns}
                    dataSource={topAttacks}
                    pagination={false}
                    size="middle"
                    loading={loading}
                />
            </Card>
        </div>
    );
};

export default OnPremDashboard;
