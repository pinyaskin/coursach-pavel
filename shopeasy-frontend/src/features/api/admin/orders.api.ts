// Admin Orders API
import { api } from '@/shared/api/client';

export interface UpdateOrderStatus {
  status: 'pending' | 'confirmed' | 'processing' | 'shipping' | 'delivered' | 'cancelled';
  tracking_number?: string;
}

export const adminOrdersApi = {
  // Get all orders
  getOrders: async (page: number = 1, pageSize: number = 20) => {
    const response = await api.get('/admin/orders', { params: { page, page_size: pageSize } });
    return response.data;
  },

  // Get single order
  getOrder: async (orderId: number) => {
    const response = await api.get(`/admin/orders/${orderId}`);
    return response.data;
  },

  // Update order status
  updateStatus: async (orderId: number, data: UpdateOrderStatus) => {
    const response = await api.patch(`/admin/orders/${orderId}/status`, data);
    return response.data;
  },

  // Cancel order
  cancelOrder: async (orderId: number, reason?: string) => {
    const response = await api.post(`/admin/orders/${orderId}/cancel`, { reason });
    return response.data;
  },
};
