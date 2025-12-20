<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2>®️ Регистрация</h2>
      <p class="subtitle">Создайте тестовый аккаунт любой роли</p>

      <el-form label-position="top">
        
        <el-form-item label="ФИО">
          <el-input v-model="form.fullname" placeholder="Иванов Иван" />
        </el-form-item>

        <el-form-item label="Придумайте логин">
          <el-input v-model="form.username" placeholder="user123" />
        </el-form-item>

        <el-form-item label="Пароль">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>

        <el-button type="primary" class="w-100" @click="handleRegister">
          Создать аккаунт
        </el-button>

        <div class="link">
          Уже есть аккаунт? <router-link to="/login">Войти</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import authApi from '@/api/auth';
import { useUserStore } from '@/stores/user';

const router = useRouter();
const userStore = useUserStore();

const form = reactive({
  fullname: '',
  username: '',
  password: ''
});

const handleRegister = async () => {
  if (!form.fullname || !form.username || !form.password) {
    ElMessage.warning('Заполните все поля');
    return;
  }
  
  try {
    await authApi.register({
      username: form.username,
      full_name: form.fullname,
      password: form.password,
      group_id: null
    });
    
    ElMessage.success('Регистрация успешна! Выполняется вход...');
    
    // Автоматически логинимся после регистрации
    try {
      const role = await userStore.login(form.username, form.password);
      
      // Редирект в зависимости от роли
      if (role === 'admin') {
        router.push('/admin');
      } else if (role === 'manager') {
        router.push('/manager');
      } else if (role === 'teacher') {
        router.push('/teacher');
      } else {
        router.push('/dashboard');
      }
    } catch (loginError) {
      // Если автологин не удался, редиректим на страницу логина
      router.push('/login');
    }
  } catch (error) {
    console.error('Ошибка регистрации:', error);
    const message = error.response?.data?.detail || 'Ошибка регистрации';
    ElMessage.error(message);
  }
};
</script>

<style scoped>
.auth-page { display: flex; justify-content: center; align-items: center; height: 100vh; background: #f0f2f5; }
.auth-card { width: 400px; }
.subtitle { color: gray; margin-bottom: 20px; font-size: 14px; }
.w-100 { width: 100%; margin-top: 10px; font-weight: bold; }
.link { text-align: center; margin-top: 15px; font-size: 14px; }
</style>