import axios from 'axios';
import { useAuthStore } from '@/stores/auth';

const api = axios.create({
  baseURL: 'http://localhost:8000', // URL of the FastAPI backend
});

// Interceptor to add the auth token to requests
api.interceptors.request.use(
  (config) => {
    // Need to get the store instance inside the interceptor
    const authStore = useAuthStore();
    const token = authStore.token;
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default api;