// Reviews API
import { api } from '@/shared/api/client';

export interface Review {
  review_id: number;
  product_id: number;
  customer_id: number;
  customer_name: string;
  rating: number;
  review_text?: string;
  review_date: string;
}

export interface CreateReviewRequest {
  product_id: number;
  rating: number;
  review_text?: string;
}

export interface ReviewResponse {
  items: Review[];
  total: number;
  page: number;
  page_size: number;
  average_rating?: number;
}

export const reviewsApi = {
  // Get product reviews
  getProductReviews: async (productId: number, page: number = 1, pageSize: number = 10): Promise<ReviewResponse> => {
    const response = await api.get<ReviewResponse>('/reviews', {
      params: { product_id: productId, page, page_size: pageSize },
    });
    return response.data;
  },

  // Create review
  createReview: async (data: CreateReviewRequest): Promise<Review> => {
    const response = await api.post<Review>('/reviews', data);
    return response.data;
  },

  // Update review
  updateReview: async (reviewId: number, data: Partial<CreateReviewRequest>): Promise<Review> => {
    const response = await api.patch<Review>(`/reviews/${reviewId}`, data);
    return response.data;
  },

  // Delete review
  deleteReview: async (reviewId: number): Promise<void> => {
    await api.delete(`/reviews/${reviewId}`);
  },
};
