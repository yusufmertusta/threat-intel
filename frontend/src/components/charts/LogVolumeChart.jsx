import React, { useState } from 'react';
import { Card, Select } from 'antd';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const { Option } = Select;

const LogVolumeChart = ({ data = [] }) => {
    const [period, setPeriod] = useState('daily');

    const defaultData = {
        daily: [
            { name: 'Mon', logs: 1240 },
            { name: 'Tue', logs: 1398 },
            { name: 'Wed', logs: 1580 },
            { name: 'Thu', logs: 1390 },
            { name: 'Fri', logs: 1780 },
            { name: 'Sat', logs: 890 },
            { name: 'Sun', logs: 750 },
        ],
        weekly: [
            { name: 'Week 1', logs: 8540 },
            { name: 'Week 2', logs: 9230 },
            { name: 'Week 3', logs: 8890 },
            { name: 'Week 4', logs: 9670 },
        ],
        monthly: [
            { name: 'Jan', logs: 34560 },
            { name: 'Feb', logs: 38920 },
            { name: 'Mar', logs: 41230 },
            { name: 'Apr', logs: 39840 },
            { name: 'May', logs: 43210 },
            { name: 'Jun', logs: 45670 },
        ],
    };

    const chartData = data.length > 0 ? data : defaultData[period];

    return (
        <Card
            title="Log Volume"
            className="chart-card fade-in"
            bordered={false}
            extra={
                <Select
                    value={period}
                    onChange={setPeriod}
                    style={{ width: 120 }}
                >
                    <Option value="daily">Daily</Option>
                    <Option value="weekly">Weekly</Option>
                    <Option value="monthly">Monthly</Option>
                </Select>
            }
            style={{ height: '100%' }}
        >
            <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="logs" fill="#1890ff" radius={[8, 8, 0, 0]} />
                </BarChart>
            </ResponsiveContainer>
        </Card>
    );
};

export default LogVolumeChart;
