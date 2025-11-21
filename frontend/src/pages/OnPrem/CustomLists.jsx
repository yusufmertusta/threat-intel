import React, { useState, useEffect } from 'react';
import { Table, Button, Input, Select, Card, Tag, Space, Modal, Form, message, Switch, Tooltip } from 'antd';
import { PlusOutlined, DeleteOutlined, SearchOutlined, CloudUploadOutlined, ReloadOutlined } from '@ant-design/icons';
import { OnPremService } from '../../services/api';

const { Option } = Select;

const CustomLists = () => {
    const [loading, setLoading] = useState(true);
    const [data, setData] = useState([]);
    const [isModalVisible, setIsModalVisible] = useState(false);
    const [form] = Form.useForm();
    const [searchText, setSearchText] = useState('');

    const fetchData = async () => {
        try {
            setLoading(true);
            const lists = await OnPremService.getCustomLists();
            setData(lists.map(item => ({ ...item, key: item.id })));
        } catch (error) {
            message.error("Failed to fetch custom lists");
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
                customer_id: "CUST-001",
                list_type: values.type,
                ioc_value: values.value,
                description: values.description,
                shared_with_cloud: values.shared,
            };

            await OnPremService.addCustomListItem(newItem);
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
            await OnPremService.deleteCustomListItem(id);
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
            render: (type) => (
                <Tag color={type === 'blacklist' ? 'error' : 'success'}>
                    {type.toUpperCase()}
                </Tag>
            ),
            filters: [
                { text: 'Blacklist', value: 'blacklist' },
                { text: 'Whitelist', value: 'whitelist' },
            ],
            onFilter: (value, record) => record.list_type === value,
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
            title: 'Shared with Cloud',
            dataIndex: 'shared_with_cloud',
            key: 'shared_with_cloud',
            render: (shared) => (
                shared ? <Tag color="blue" icon={<CloudUploadOutlined />}>SHARED</Tag> : <Tag>LOCAL</Tag>
            )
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
                title="Custom Blacklist / Whitelist Management"
                extra={
                    <Space>
                        <Button icon={<ReloadOutlined />} onClick={fetchData}>Refresh</Button>
                        <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalVisible(true)}>
                            Add New Item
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
                title="Add New List Item"
                open={isModalVisible}
                onCancel={() => setIsModalVisible(false)}
                footer={null}
            >
                <Form form={form} layout="vertical" onFinish={handleAdd}>
                    <Form.Item name="type" label="List Type" rules={[{ required: true }]}>
                        <Select>
                            <Option value="blacklist">Blacklist</Option>
                            <Option value="whitelist">Whitelist</Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="value" label="IP Address or Domain" rules={[{ required: true }]}>
                        <Input placeholder="e.g. 192.168.1.1 or malicious.com" />
                    </Form.Item>
                    <Form.Item name="description" label="Description">
                        <Input.TextArea rows={2} />
                    </Form.Item>
                    <Form.Item name="shared" label="Share with Cloud Intelligence?" valuePropName="checked">
                        <Switch />
                    </Form.Item>
                    <Form.Item>
                        <Button type="primary" htmlType="submit" block>
                            Add Item
                        </Button>
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    );
};

export default CustomLists;
