import React from 'react';
import { Card, Statistic } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined } from '@ant-design/icons';

const StatCard = ({ title, value, prefix, suffix, icon, trend, trendValue, color = '#1890ff' }) => {
    return (
        <Card
            className="stat-card fade-in"
            bordered={false}
            style={{
                borderRadius: 12,
                background: '#fff',
            }}
        >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div style={{ flex: 1 }}>
                    <Statistic
                        title={title}
                        value={value}
                        prefix={prefix}
                        suffix={suffix}
                        valueStyle={{ color, fontWeight: 700 }}
                    />
                    {trend && (
                        <div style={{ marginTop: 8, fontSize: 12, color: trend === 'up' ? '#52c41a' : '#ff4d4f' }}>
                            {trend === 'up' ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                            <span style={{ marginLeft: 4 }}>{trendValue}</span>
                        </div>
                    )}
                </div>
                {icon && (
                    <div
                        style={{
                            fontSize: 32,
                            color,
                            opacity: 0.3,
                            marginLeft: 16,
                        }}
                    >
                        {icon}
                    </div>
                )}
            </div>
        </Card>
    );
};

export default StatCard;
