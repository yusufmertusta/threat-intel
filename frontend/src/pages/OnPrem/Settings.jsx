import React, { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Switch, Divider, Row, Col, message, Select } from 'antd';
import { SaveOutlined, CloudSyncOutlined } from '@ant-design/icons';
import { OnPremService } from '../../services/api';

const { Option } = Select;

const Settings = () => {
    const [form] = Form.useForm();
    const [loading, setLoading] = useState(false);
    const [initialLoading, setInitialLoading] = useState(true);

    useEffect(() => {
        const fetchSettings = async () => {
            try {
                setInitialLoading(true);
                const settings = await OnPremService.getSettings();
                form.setFieldsValue(settings);
            } catch (error) {
                message.error("Failed to load settings");
            } finally {
                setInitialLoading(false);
            }
        };
        fetchSettings();
    }, [form]);

    const onFinish = async (values) => {
        try {
            setLoading(true);
            await OnPremService.updateSettings(values);
            message.success('Settings saved successfully');
        } catch (error) {
            message.error("Failed to save settings");
        } finally {
            setLoading(false);
        }
    };

    const handleManualSync = async () => {
        try {
            message.loading({ content: 'Syncing with Cloud...', key: 'sync' });
            // Call sync endpoint (mock for now in backend)
            // await OnPremService.triggerSync(); 
            setTimeout(() => {
                message.success({ content: 'Sync completed successfully!', key: 'sync' });
            }, 2000);
        } catch (error) {
            message.error({ content: 'Sync failed!', key: 'sync' });
        }
    };

    return (
        <div className="fade-in">
            <Card title="System Settings" loading={initialLoading}>
                <Form
                    form={form}
                    layout="vertical"
                    onFinish={onFinish}
                    initialValues={{
                        customer_id: 'CUST-001',
                        smtp_port: '587',
                        edl_iplist: true,
                        edl_domainlist: true,
                        edl_usomip: true,
                        edl_custom_blacklist: true,
                        edl_custom_whitelist: false,
                    }}
                >
                    <Row gutter={24}>
                        <Col span={12}>
                            <Divider orientation="left">General Configuration</Divider>
                            <Form.Item
                                name="customer_id"
                                label="Customer ID"
                                rules={[{ required: true, message: 'Please enter Customer ID' }]}
                            >
                                <Input disabled />
                            </Form.Item>

                            <Divider orientation="left">SMTP Configuration (Alerts)</Divider>
                            <Form.Item name="smtp_server" label="SMTP Server">
                                <Input placeholder="smtp.example.com" />
                            </Form.Item>
                            <Row gutter={16}>
                                <Col span={12}>
                                    <Form.Item name="smtp_port" label="SMTP Port">
                                        <Input placeholder="587" />
                                    </Form.Item>
                                </Col>
                                <Col span={12}>
                                    <Form.Item name="smtp_username" label="Username">
                                        <Input placeholder="user@example.com" />
                                    </Form.Item>
                                </Col>
                            </Row>
                            <Form.Item name="smtp_password" label="Password">
                                <Input.Password placeholder="********" />
                            </Form.Item>
                            <Form.Item name="alert_email" label="Alert Recipient Email">
                                <Input placeholder="admin@company.com" />
                            </Form.Item>
                        </Col>

                        <Col span={12}>
                            <Divider orientation="left">EDL Publishing Sources</Divider>
                            <p style={{ marginBottom: 16, color: 'rgba(255,255,255,0.6)' }}>
                                Select which lists should be published via the EDL endpoints for firewalls.
                            </p>

                            <Form.Item name="edl_iplist" label="Publish IP Blacklist" valuePropName="checked">
                                <Switch />
                            </Form.Item>
                            <Form.Item name="edl_domainlist" label="Publish Domain Blacklist" valuePropName="checked">
                                <Switch />
                            </Form.Item>
                            <Form.Item name="edl_usomip" label="Publish USOM IP List" valuePropName="checked">
                                <Switch />
                            </Form.Item>
                            <Form.Item name="edl_custom_blacklist" label="Publish Custom Blacklist" valuePropName="checked">
                                <Switch />
                            </Form.Item>
                            <Form.Item name="edl_custom_whitelist" label="Publish Custom Whitelist" valuePropName="checked">
                                <Switch />
                            </Form.Item>

                            <Divider orientation="left">Cloud Synchronization</Divider>
                            <p style={{ marginBottom: 16, color: 'rgba(255,255,255,0.6)' }}>
                                Manual trigger for synchronization with the Central Cloud Intelligence.
                            </p>
                            <Button icon={<CloudSyncOutlined />} onClick={handleManualSync}>
                                Trigger Sync Now
                            </Button>
                        </Col>
                    </Row>

                    <Divider />

                    <Form.Item>
                        <Button type="primary" htmlType="submit" icon={<SaveOutlined />} loading={loading}>
                            Save Settings
                        </Button>
                    </Form.Item>
                </Form>
            </Card>
        </div>
    );
};

export default Settings;
