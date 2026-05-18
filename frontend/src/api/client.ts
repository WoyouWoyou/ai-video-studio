import axios from 'axios';

export const api = axios.create({
  baseURL: '',
  timeout: 120000
});

api.interceptors.response.use(
  (res) => res,
  (error) => {
    const message = error.response?.data?.message || error.message || '请求失败';
    console.error('[AI Video Studio API]', message, error.response?.data);
    return Promise.reject(error);
  }
);

