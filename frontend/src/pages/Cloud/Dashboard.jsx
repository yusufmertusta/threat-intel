import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Table, Tag, Space, Button, message } from 'antd';
import {
    CloudServerOutlined,
    GlobalOutlined,
    SafetyCertificateOutlined,
    WarningOutlined,
    ExportOutlined,
    ReloadOutlined
} from '@ant-design/icons';
import StatCard from '../../components/StatCard';
import SeverityChart from '../../components/charts/SeverityChart';
import AttackTypeChart from '../../components/charts/AttackTypeChart';
import { CloudService } from '../../services/api';

const CloudDashboard = () => {
    const [loading, setLoading] = useState(true);
    const [stats, setStats] = useState({
        total_iocs: 0,
        onprem_instances: 0,
        osint_sources: 0,
        fp_queue: 0
    });
    const [attackTypeData, setAttackTypeData] = useState([]);
    const [severityData, setSeverityData] = useState([]);
    const [osintSources, setOsintSources] = useState([]);

    const fetchData = async () => {
        try {
            setLoading(true);
            const [statsData, attackType, severity, sources] = await Promise.all([
                CloudService.getStats(),
                CloudService.getChartData('attack_type'),
                CloudService.getChartData('severity'),
                CloudService.getOSINTSources()
            ]);

            setStats(statsData);
            setAttackTypeData(attackType);
            setSeverityData(severity);
            setOsintSources(sources.map(s => ({ ...s, key: s.id })));
        } catch (error) {
            console.error("Failed to fetch cloud dashboard data", error);
            message.error("Failed to load dashboard data");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 60000); // Poll every minute
        return () => clearInterval(interval);
    }, []);

    const handleExport = async (format) => {
        try {
            message.loading({ content: `Generating ${format.toUpperCase()} export...`, key: 'export' });
            // In a real app, this would trigger a download
            const data = await CloudService.getExportData();
            console.log("Export data:", data);
            setTimeout(() => {
                message.success({ content: `Exported ${data.length} IOCs to ${format.toUpperCase()}`, key: 'export' });
            }, 1000);
        } catch (error) {
            message.error({ content: 'Export failed', key: 'export' });
        }
    };

    const sourceColumns = [
        { title: 'Source Name', dataIndex: 'name', key: 'name' },
        {
            title: 'Type',
            dataIndex: 'type',
            key: 'type',
            render: (type) => <Tag color={type === 'Paid' ? 'gold' : 'blue'}>{type}</Tag>
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status) => <Tag color="success">{status}</Tag>
        },
        { title: 'IOC Count', dataIndex: 'ioc_count', key: 'ioc_count' },
        { title: 'Last Update', dataIndex: 'last_updated', key: 'last_updated', render: (d) => new Date(d).toLocaleString() },
    ];

    return (
        <div className="fade-in">
            {/* Stats Row */}
            <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Total Aggregated IOCs"
                        value={stats.total_iocs}
                        icon={<SafetyCertificateOutlined />}
                        color="#1890ff"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Connected On-Prem Instances"
                        value={stats.onprem_instances}
                        icon={<CloudServerOutlined />}
                        color="#52c41a"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="Active OSINT Sources"
                        value={stats.osint_sources}
                        icon={<GlobalOutlined />}
                        color="#722ed1"
                    />
                </Col>
                <Col xs={24} sm={12} md={6}>
                    <StatCard
                        title="False Positive Queue"
                        value={stats.fp_queue}
                        icon={<WarningOutlined />}
                        color="#faad14"
                        trend={stats.fp_queue > 0 ? "up" : "neutral"}
                        trendValue={stats.fp_queue > 0 ? "Needs Review" : "All Clear"}
                    />
                </Col>
            </Row>

            {/* Charts Row */}
            <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
                <Col xs={24} md={12}>
                    <AttackTypeChart data={attackTypeData} />
                </Col>
                <Col xs={24} md={12}>
                    <SeverityChart data={severityData} />
                </Col>
            </Row>

            {/* Intelligence Sources Table */}
            <Card
                title="Threat Intelligence Sources"
                className="fade-in"
                extra={<Button icon={<ReloadOutlined />} onClick={fetchData}>Refresh</Button>}
                style={{ marginBottom: 24 }}
            >
                <Table
                    columns={sourceColumns}
                    dataSource={osintSources}
                    pagination={false}
                    loading={loading}
                />
            </Card>

            {/* Export Actions */}
            <Card title="Export Intelligence" className="fade-in">
                <Space size="large">
                    <Button type="primary" icon={<ExportOutlined />} size="large" onClick={() => handleExport('stix')}>
                        Export STIX 2.1
                    </Button>
                    <Button icon={<ExportOutlined />} size="large" onClick={() => handleExport('csv')}>
                        Export CSV
                    </Button>
                    <Button icon={<ExportOutlined />} size="large" onClick={() => handleExport('json')}>
                        Export JSON
                    </Button>
                    <Button type="dashed" icon={<ExportOutlined />} size="large" onClick={() => handleExport('txt')}>
                        Export TXT (Firewall Ready)
                    </Button>
                </Space>
            </Card>
        </div>
    );
};

export default CloudDashboard;
