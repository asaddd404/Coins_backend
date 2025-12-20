// src/api/index.js
import axios from 'axios';

// Укажи здесь адрес твоего FastAPI сервера
const apiClient = axios.create({
  baseURL: 'http://127.0.0.1:8000', // Или твой реальный IP
  headers: {
    'Content-Type': 'application/json',
  },
});

// Автоматически подставляем токен, если он есть
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    // Убеждаемся, что токен передается правильно
    config.headers.Authorization = `Bearer ${token}`;
    console.log('Interceptor: Adding token to request:', config.url, token ? `${token.substring(0, 20)}...` : 'None');
  } else {
    console.log('Interceptor: No token found for request:', config.url);
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

// Обработка ошибок ответа
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Если получили 401, очищаем токен
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      // Редирект на логин, если не на странице логина
      if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default apiClient;