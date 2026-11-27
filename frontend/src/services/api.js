import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 30000,
});

export const checkHealth = async () => {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export const predictDigit = async (imageBase64) => {
  try {
    const response = await api.post('/api/predict', { image: imageBase64 });
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export const predictFromFile = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/predict', formData);
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export const getModelInfo = async () => {
  try {
    const response = await api.get('/api/model-info');
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export const getMetrics = async () => {
  try {
    const response = await api.get('/api/metrics');
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export const getHistory = async () => {
  try {
    const response = await api.get('/api/history');
    return response.data;
  } catch (error) {
    throw error.response?.data?.detail || error.message;
  }
};

export default api;
