import apiClient from './index';

export default {
  // POST /auth/login
  // Формат OAuth2 (application/x-www-form-urlencoded)
  login(username, password) {
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);
    
    return apiClient.post('/auth/login', params.toString(), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
  },

  // POST /users/ (Регистрация)
  register(userData) {
    // userData = { username, full_name, password, role, group_id }
    return apiClient.post('/users/', userData);
  }
};