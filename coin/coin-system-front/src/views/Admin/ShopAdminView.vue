<template>
  <div class="admin-shop">
    <div class="page-header">
      <h2>🛍️ Управление Магазином</h2>
      <el-button type="primary" :icon="Plus" @click="openCreateModal">Добавить товар</el-button>
    </div>

    <el-table :data="products" border stripe style="width: 100%" v-loading="products.length === 0">
      <el-table-column prop="id" label="ID" width="60" />
      
      <el-table-column label="Изображение" width="100" align="center">
        <template #default="scope">
          <img v-if="scope.row.image_url" :src="scope.row.image_url" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />
          <span v-else>—</span>
        </template>
      </el-table-column>

      <el-table-column prop="name" label="Название" />
      <el-table-column prop="description" label="Описание" />
      <el-table-column prop="price" label="Цена (коинов)" width="120" sortable />
      <el-table-column prop="quantity" label="Количество" width="100" />
      
      <el-table-column label="Действия" width="150" align="right">
        <template #default="scope">
          <el-button size="small" :icon="Edit" circle @click="handleEdit(scope.row)" />
          <el-button size="small" type="danger" :icon="Delete" circle @click="handleDelete(scope.row)" />
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? 'Редактировать товар' : 'Новый товар'" width="500px">
      <el-form label-position="top">
        <el-form-item label="Название" required>
          <el-input v-model="form.name" placeholder="Например: Стикерпак" />
        </el-form-item>
        
        <el-form-item label="Описание">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="Описание товара" />
        </el-form-item>
        
        <el-form-item label="Цена (коинов)" required>
          <el-input-number v-model="form.price" :min="1" style="width: 100%" />
        </el-form-item>

        <el-form-item label="Количество" required>
          <el-input-number v-model="form.quantity" :min="0" style="width: 100%" />
        </el-form-item>
        
        <el-form-item label="URL изображения">
          <el-input v-model="form.image_url" placeholder="https://example.com/image.jpg" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">Отмена</el-button>
        <el-button type="primary" @click="saveProduct">Сохранить</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { Plus, Edit, Delete } from '@element-plus/icons-vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import shopApi from '@/api/shop';

const products = ref([]);
const dialogVisible = ref(false);
const isEdit = ref(false);
const form = reactive({ 
  id: null, 
  name: '', 
  price: 50, 
  description: '',
  quantity: 1,
  image_url: ''
});

// Загружаем товары при монтировании компонента
onMounted(async () => {
  await loadProducts();
});

const loadProducts = async () => {
  try {
    const response = await shopApi.getProducts();
    products.value = response.data;
  } catch (error) {
    console.error('Ошибка загрузки товаров:', error);
    ElMessage.error('Не удалось загрузить товары');
  }
};

const openCreateModal = () => {
  isEdit.value = false;
  form.id = null;
  form.name = '';
  form.price = 50;
  form.description = '';
  form.quantity = 1;
  form.image_url = '';
  dialogVisible.value = true;
};

const handleEdit = (row) => {
  isEdit.value = true;
  form.id = row.id;
  form.name = row.name;
  form.price = row.price;
  form.description = row.description || '';
  form.quantity = row.quantity || 1;
  form.image_url = row.image_url || '';
  dialogVisible.value = true;
};

const saveProduct = async () => {
  try {
    if (isEdit.value) {
      // Обновляем существующий товар
      await shopApi.updateProduct(form.id, {
        name: form.name,
        price: form.price,
        description: form.description,
        quantity: form.quantity,
        image_url: form.image_url
      });
      ElMessage.success('Товар обновлен!');
    } else {
      // Создаем новый товар
      await shopApi.createProduct({
        name: form.name,
        price: form.price,
        description: form.description,
        quantity: form.quantity,
        image_url: form.image_url
      });
      ElMessage.success('Товар создан!');
    }
    dialogVisible.value = false;
    await loadProducts(); // Перезагружаем список товаров
  } catch (error) {
    console.error('Ошибка сохранения товара:', error);
    const message = error.response?.data?.detail || 'Ошибка сохранения товара';
    ElMessage.error(message);
  }
};

const handleDelete = (row) => {
  ElMessageBox.confirm('Удалить этот товар?', 'Warning', { type: 'warning' })
    .then(async () => {
      try {
        await shopApi.deleteProduct(row.id);
        ElMessage.success('Товар удален');
        await loadProducts(); // Перезагружаем список товаров
      } catch (error) {
        console.error('Ошибка удаления товара:', error);
        const message = error.response?.data?.detail || 'Ошибка удаления товара';
        ElMessage.error(message);
      }
    })
    .catch(() => {
      // Пользователь отменил удаление
    });
};
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.product-icon { width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; margin: 0 auto; }
</style>