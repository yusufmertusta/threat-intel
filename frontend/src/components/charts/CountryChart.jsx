import React from 'react';
import { Card } from 'antd';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const COLORS = ['#1890ff', '#52c41a', '#faad14', '#f5222d', '#722ed1'];

const CountryChart = ({ data = [] }) => {
    const defaultData = data.length > 0 ? data : [
        { name: 'China', value: 342 },
        { name: 'Russia', value: 289 },
        { name: 'USA', value: 198 },
        { name: 'Iran', value: 156 },
        { name: 'Others', value: 287 },
    ];

    return (
        <Card
            title="Source Country Distribution"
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

export default CountryChart;
