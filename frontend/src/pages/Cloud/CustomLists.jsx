import React, { useState, useEffect } from 'react';
import { Table, Button, Input, Card, Tag, Space, Modal, Form, message, Switch } from 'antd';
import { PlusOutlined, DeleteOutlined, SearchOutlined, CloudUploadOutlined, ReloadOutlined } from '@ant-design/icons';
import { CloudService } from '../../services/api';

const CloudCustomLists = () => {
    const [loading, setLoading] = useState(true);
    const [data, setData] = useState([]);
    const [isModalVisible, setIsModalVisible] = useState(false);
    const [form] = Form.useForm();
    const [searchText, setSearchText] = useState('');

    const fetchData = async () => {
        try {
            setLoading(true);
            const lists = await CloudService.getCustomLists();
            setData(lists.map(item => ({ ...item, key: item.id })));
        } catch (error) {
            message.error("Failed to fetch cloud custom lists");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    const handleAdd = async (values) => {
        try {
            const newItem = {
                customer_id: "CLOUD-ADMIN",
                list_type: "blacklist", // Cloud only manages blacklists typically
                ioc_value: values.value,
                description: values.description,
                shared_with_cloud: true,
            };

            await CloudService.addCustomListItem(newItem);
            message.success('Item added successfully');
            setIsModalVisible(false);
            form.resetFields();
            fetchData();
        } catch (error) {
            message.error("Failed to add item");
        }
    };

    const handleDelete = async (id) => {
        try {
            await CloudService.deleteCustomListItem(id);
            message.success('Item deleted successfully');
            fetchData();
        } catch (error) {
            message.error("Failed to delete item");
        }
    };

    const columns = [
        {
            title: 'Type',
            dataIndex: 'list_type',
            key: 'list_type',
            render: (type) => <Tag color="error">BLACKLIST</Tag>,
        },
        {
            title: 'Value (IP/Domain)',
            dataIndex: 'ioc_value',
            key: 'ioc_value',
            filteredValue: searchText ? [searchText] : null,
            onFilter: (value, record) => record.ioc_value.toLowerCase().includes(value.toLowerCase()),
        },
        {
            title: 'Description',
            dataIndex: 'description',
            key: 'description',
        },
        {
            title: 'Date Added',
            dataIndex: 'created_at',
            key: 'created_at',
            render: (date) => new Date(date).toLocaleString(),
            sorter: (a, b) => new Date(a.created_at) - new Date(b.created_at),
        },
        {
            title: 'Action',
            key: 'action',
            render: (_, record) => (
                <Button
                    type="text"
                    danger
                    icon={<DeleteOutlined />}
                    onClick={() => handleDelete(record.id)}
                />
            ),
        },
    ];

    return (
        <div className="fade-in">
            <Card
                title="Global Cloud Blacklist Management"
                extra={
                    <Space>
                        <Button icon={<ReloadOutlined />} onClick={fetchData}>Refresh</Button>
                        <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
                            Add Global Blacklist Item
                        </Button>
                    </Space>
                }
            >
                <div style={{ marginBottom: 16 }}>
                    <Input
                        placeholder="Search IP or Domain"
                        prefix={<SearchOutlined />}
                        onChange={e => setSearchText(e.target.value)}
                        style={{ width: 300 }}
                    />
                </div>
                <Table
                    columns={columns}
                    dataSource={data}
                    loading={loading}
                    rowKey="id"
                />
            </Card>

            <Modal
                title="Add Global Blacklist Item"
                open={isModalVisible}
                onCancel={() => setIsModalVisible(false)}
                footer={null}
            >
                <Form form={form} layout="vertical" onFinish={handleAdd}>
                    <Form.Item name="value" label="IP Address or Domain" rules={[{ required: true }]}>
                        <Input placeholder="e.g. 192.168.1.1 or malicious.com" />
                    </Form.Item>
                    <Form.Item name="description" label="Description" rules={[{ required: true }]}>
                        <Input.TextArea rows={2} placeholder="Reason for global blocking" />
                    </Form.Item>
                    <Form.Item>
                        <Button type="primary" htmlType="submit" block>
                            Add to Global Blacklist
                        </Button>
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    );
};

export default CloudCustomLists;
