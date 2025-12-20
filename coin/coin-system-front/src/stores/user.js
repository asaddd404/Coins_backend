// src/stores/user.js
import { defineStore } from 'pinia'
import apiClient from '@/api' 

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,         // Здесь будет лежать объект пользователя (id, role, name)
    token: localStorage.getItem('access_token') || null, // Берем токен из памяти браузера
  }),

  getters: {
    isAuthenticated: (state) => !!state.token, // Проверка: вошел ли юзер?
    isAdmin: (state) => state.user?.role === 'admin', // Проверка: админ ли это?
  },

  actions: {
    // Загрузка данных пользователя по токену (для восстановления сессии)
    async fetchUser() {
      if (!this.token) {
        return;
      }
      try {
        const userResponse = await apiClient.get('/users/me');
        this.user = userResponse.data;
      } catch (error) {
        console.error('Ошибка загрузки данных пользователя:', error);
        // Если токен невалидный, очищаем его
        this.token = null;
        this.user = null;
        localStorage.removeItem('access_token');
      }
    },

    // Действие ВХОДА
    async login(username, password) {
      try {
        // 1. Отправляем логин/пароль на бэкенд
        const params = new URLSearchParams();
        params.append('username', username);
        params.append('password', password);
        
        const response = await apiClient.post('/auth/login', params.toString(), {
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
        });

        // 2. Получаем токен и роль
        const { access_token, role } = response.data;
        console.log('Received token:', access_token ? `${access_token.substring(0, 20)}...` : 'None');
        console.log('Received role:', role);
        
        // 3. ВАЖНО: Сначала сохраняем токен в localStorage и state
        // чтобы interceptor мог его использовать для следующего запроса
        this.token = access_token;
        localStorage.setItem('access_token', access_token);
        console.log('Token saved to localStorage');
        
        // 4. Теперь получаем данные пользователя (явно передаем токен в заголовке)
        console.log('Making request to /users/me with token:', access_token ? `${access_token.substring(0, 20)}...` : 'None');
        const userResponse = await apiClient.get('/users/me', {
          headers: {
            'Authorization': `Bearer ${access_token}`
          }
        });
        console.log('User data received:', userResponse.data);
        const user_data = userResponse.data;
        
        // 5. Сохраняем данные пользователя в store
        this.user = user_data;
        
        // 6. Возвращаем роль, чтобы знать, куда редиректить (в админку или магазин)
        return role; 

      } catch (error) {
        console.error('Ошибка входа:', error);
        // Очищаем токен при ошибке
        this.token = null;
        localStorage.removeItem('access_token');
        throw error;
      }
    },

    // Действие ВЫХОДА
    logout() {
      this.token = null;
      this.user = null;
      localStorage.removeItem('access_token');
      // Можно сделать редирект на логин тут, или в компоненте
      window.location.href = '/login'; 
    }
  }
})