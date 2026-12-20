
import axios from 'axios';

const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV
    ? 'http://127.0.0.1:8000'
    : 'https://health-insurance-claim-api.onrender.com');

const api = axios.create({
  baseURL: `${apiBaseUrl.replace(/\/+$/, '')}/api`,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('hitc_token');

  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }

  return config;
});

export default api;
