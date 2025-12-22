import apiClient from './index'

export default {
  // Получить всех пользователей
  getUsers() {
    return apiClient.get('/users/')
  },

  // Создать пользователя
  createUser(data) {
    return apiClient.post('/users/', data)
  },

  // Обновить пользователя
  updateUser(id, data) {
    return apiClient.put(`/users/${id}`, data)
  },

  // Удалить пользователя
  deleteUser(id) {
    return apiClient.delete(`/users/${id}`)
  }
}