// Admin Products API
import { api } from '@/shared/api/client';

export interface ProductFormData {
  sku: string;
  name: string;
  description?: string;
  price: number;
  weight?: number;
  brand?: string;
  is_active: boolean;
  supplier_id?: number;
  category_id?: number;
}

export const adminProductsApi = {
  // Get all products (admin view)
  getProducts: async (page: number = 1, pageSize: number = 20) => {
    const response = await api.get('/products', { params: { page, page_size: pageSize } });
    return response.data;
  },

  // Get single product
  getProduct: async (id: number) => {
    const response = await api.get(`/products/${id}`);
    return response.data;
  },

  // Create product
  createProduct: async (data: ProductFormData) => {
    const response = await api.post('/products', data);
    return response.data;
  },

  // Update product
  updateProduct: async (id: number, data: Partial<ProductFormData>) => {
    const response = await api.patch(`/products/${id}`, data);
    return response.data;
  },

  // Delete product
  deleteProduct: async (id: number) => {
    await api.delete(`/products/${id}`);
  },

  // Toggle product active status
  toggleActive: async (id: number) => {
    const response = await api.patch(`/products/${id}/toggle-active`);
    return response.data;
  },
};
