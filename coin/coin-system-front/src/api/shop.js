import apiClient from './index';

export default {
  // GET /shop/products
  getProducts() {
    return apiClient.get('/shop/products');
  },

  // POST /shop/orders (Покупка товара)
  buyProduct(productId) {
    return apiClient.post('/shop/orders', { product_id: productId });
  },

  // POST /shop/products (Для админа/менеджера - создание товара)
  createProduct(productData) {
    return apiClient.post('/shop/products', productData);
  },

  // PUT /shop/products/{id} (Для админа/менеджера - обновление товара)
  updateProduct(productId, productData) {
    return apiClient.put(`/shop/products/${productId}`, productData);
  },

  // DELETE товара (через обновление is_active)
  deleteProduct(productId) {
    return apiClient.put(`/shop/products/${productId}`, { is_active: false });
  }
};