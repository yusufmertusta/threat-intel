import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { ConfigProvider, theme } from 'antd';
import OnPremLayout from './layouts/OnPremLayout';
import CloudLayout from './layouts/CloudLayout';
import Login from './pages/Login';
import { AuthProvider, useAuth } from './context/AuthContext';
import './styles/App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { token } = useAuth();
  const location = useLocation();

  if (!token) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
};

function App() {
  return (
    <ConfigProvider
      theme={{
        algorithm: theme.defaultAlgorithm,
        token: {
          colorPrimary: '#1890ff',
          borderRadius: 8,
          fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
        },
      }}
    >
      <AuthProvider>
        <Router>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/" element={<Navigate to="/onprem" replace />} />

            <Route path="/onprem/*" element={
              <ProtectedRoute>
                <OnPremLayout />
              </ProtectedRoute>
            } />

            <Route path="/cloud/*" element={
              <ProtectedRoute>
                <CloudLayout />
              </ProtectedRoute>
            } />
          </Routes>
        </Router>
      </AuthProvider>
    </ConfigProvider>
  );
}

export default App;
