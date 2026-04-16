// Orders API
import { api } from '@/shared/api/client';
import type { Order, PaginatedResponse } from '@/entities/types';

export interface CreateOrderRequest {
  delivery_address_id?: number;
  payment_address_id?: number;
  notes?: string;
}

export const ordersApi = {
  // Get user orders
  getOrders: async (page: number = 1, pageSize: number = 10): Promise<PaginatedResponse<Order>> => {
    const response = await api.get<PaginatedResponse<Order>>('/orders', {
      params: { page, page_size: pageSize },
    });
    return response.data;
  },

  // Get single order by ID
  getOrder: async (orderId: number): Promise<Order> => {
    const response = await api.get<Order>(`/orders/${orderId}`);
    return response.data;
  },

  // Create new order
  createOrder: async (data: CreateOrderRequest): Promise<Order> => {
    const response = await api.post<Order>('/orders', data);
    return response.data;
  },

  // Cancel order
  cancelOrder: async (orderId: number): Promise<Order> => {
    const response = await api.post<Order>(`/orders/${orderId}/cancel`);
    return response.data;
  },
};
