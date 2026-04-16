// Cart API
import { api } from '@/shared/api/client';
import type { CartItem } from '@/entities/types';

export interface AddToCartRequest {
  product_id: number;
  quantity: number;
}

export interface UpdateCartRequest {
  quantity: number;
}

export const cartApi = {
  // Get cart items
  getCart: async (): Promise<CartItem[]> => {
    const response = await api.get<CartItem[]>('/cart');
    return response.data;
  },

  // Add item to cart
  addToCart: async (data: AddToCartRequest): Promise<CartItem[]> => {
    const response = await api.post<CartItem[]>('/cart/items', data);
    return response.data;
  },

  // Update item quantity
  updateQuantity: async (productId: number, quantity: number): Promise<CartItem[]> => {
    const response = await api.patch<CartItem[]>(`/cart/items/${productId}`, { quantity });
    return response.data;
  },

  // Remove item from cart
  removeFromCart: async (productId: number): Promise<CartItem[]> => {
    const response = await api.delete<CartItem[]>(`/cart/items/${productId}`);
    return response.data;
  },

  // Clear cart
  clearCart: async (): Promise<void> => {
    await api.delete('/cart');
  },
};
