// Wishlist API
import { api } from '@/shared/api/client';

export interface WishlistItem {
  id: number;
  product_id: number;
  product_name: string;
  product_price: number;
  product_image_url?: string;
  created_at: string;
}

export interface WishlistResponse {
  items: WishlistItem[];
  total: number;
}

export const wishlistApi = {
  // Get wishlist
  getWishlist: async (): Promise<WishlistResponse> => {
    const response = await api.get<WishlistResponse>('/wishlist');
    return response.data;
  },

  // Add to wishlist
  addToWishlist: async (productId: number): Promise<WishlistItem> => {
    const response = await api.post<WishlistItem>(`/wishlist/items/${productId}`);
    return response.data;
  },

  // Remove from wishlist
  removeFromWishlist: async (productId: number): Promise<void> => {
    await api.delete(`/wishlist/items/${productId}`);
  },

  // Check if product is in wishlist
  checkWishlist: async (productId: number): Promise<{ product_id: number; is_in_wishlist: boolean }> => {
    const response = await api.get(`/wishlist/check/${productId}`);
    return response.data;
  },
};
