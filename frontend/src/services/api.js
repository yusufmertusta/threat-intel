import axios from 'axios';

// Create axios instances for On-Prem and Cloud APIs
// Using environment variables for production deployment

// On-Prem API (Default Port 9000)
const onPremApi = axios.create({
    baseURL: import.meta.env.VITE_ONPREM_API_URL || 'http://localhost:9000',
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json',
    }
});

// Cloud API (Default Port 9001)
const cloudApi = axios.create({
    baseURL: import.meta.env.VITE_CLOUD_API_URL || 'http://localhost:9001',
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json',
    }
});

// Add Request Interceptors to attach token
const addTokenInterceptor = (instance) => {
    instance.interceptors.request.use(
        (config) => {
            const token = localStorage.getItem('token');
            if (token) {
                config.headers['Authorization'] = `Bearer ${token}`;
            }
            return config;
        },
        (error) => Promise.reject(error)
    );
};

addTokenInterceptor(onPremApi);
addTokenInterceptor(cloudApi);

// --- On-Prem Services ---

export const OnPremService = {
    getStats: async () => {
        const response = await onPremApi.get('/dashboard/stats');
        return response.data;
    },

    getChartData: async (chartType) => {
        const response = await onPremApi.get(`/dashboard/charts/${chartType}`);
        return response.data;
    },

    getTopAttacks: async () => {
        const response = await onPremApi.get('/dashboard/top_attacks');
        return response.data;
    },

    getSettings: async () => {
        const response = await onPremApi.get('/settings');
        return response.data;
    },

    updateSettings: async (settings) => {
        const response = await onPremApi.post('/settings', settings);
        return response.data;
    },

    getCustomLists: async () => {
        const response = await onPremApi.get('/lists/custom');
        return response.data;
    },

    addCustomListItem: async (item) => {
        const response = await onPremApi.post('/lists/custom', item);
        return response.data;
    },

    deleteCustomListItem: async (itemId) => {
        const response = await onPremApi.delete(`/lists/custom/${itemId}`);
        return response.data;
    }
};

// --- Cloud Services ---

export const CloudService = {
    getStats: async () => {
        const response = await cloudApi.get('/dashboard/stats');
        return response.data;
    },

    getChartData: async (chartType) => {
        const response = await cloudApi.get(`/dashboard/charts/${chartType}`);
        return response.data;
    },

    getExportData: async () => {
        const response = await cloudApi.get('/intelligence/export');
        return response.data;
    },

    getFalsePositives: async () => {
        const response = await cloudApi.get('/false-positive');
        return response.data;
    },

    reportFalsePositive: async (report) => {
        const response = await cloudApi.post('/false-positive', report);
        return response.data;
    },

    updateFalsePositiveStatus: async (id, status, notes) => {
        const response = await cloudApi.put(`/false-positive/${id}/status`, null, {
            params: { status, admin_notes: notes }
        });
        return response.data;
    },

    getOSINTSources: async () => {
        const response = await cloudApi.get('/osint/sources');
        return response.data;
    },

    getCustomLists: async () => {
        const response = await cloudApi.get('/lists/custom');
        return response.data;
    },

    addCustomListItem: async (item) => {
        const response = await cloudApi.post('/lists/custom', item);
        return response.data;
    },

    deleteCustomListItem: async (itemId) => {
        const response = await cloudApi.delete(`/lists/custom/${itemId}`);
        return response.data;
    }
};
