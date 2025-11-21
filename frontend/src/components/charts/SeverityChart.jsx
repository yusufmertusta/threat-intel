import React from 'react';
import { Card } from 'antd';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const COLORS = ['#ff4d4f', '#fa8c16', '#fadb14'];

const SeverityChart = ({ data = [] }) => {
    const defaultData = data.length > 0 ? data : [
        { name: 'Critical', value: 145 },
        { name: 'High', value: 289 },
        { name: 'Medium', value: 421 },
    ];

    return (
        <Card
            title="Severity Distribution"
            className="chart-card fade-in"
            bordered={false}
            style={{ height: '100%' }}
        >
            <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                    <Pie
                        data={defaultData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                    >
                        {defaultData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        </Card>
    );
};

export default SeverityChart;
