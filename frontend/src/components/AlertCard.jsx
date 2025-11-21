import React from 'react';
import { Alert } from 'antd';
import {
    WarningOutlined,
    CloseCircleOutlined,
    InfoCircleOutlined,
    ExclamationCircleOutlined
} from '@ant-design/icons';

const AlertCard = ({ type = 'warning', message, description, closable = true, onClose }) => {
    const getIcon = () => {
        switch (type) {
            case 'error':
                return <CloseCircleOutlined />;
            case 'info':
                return <InfoCircleOutlined />;
            case 'warning':
                return <ExclamationCircleOutlined />;
            default:
                return <WarningOutlined />;
        }
    };

    return (
        <Alert
            className="alert-card alert-enter"
            type={type}
            message={message}
            description={description}
            showIcon
            icon={getIcon()}
            closable={closable}
            onClose={onClose}
            style={{
                marginBottom: 16,
                borderRadius: 8,
                border: 'none',
                boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
            }}
        />
    );
};

export default AlertCard;
