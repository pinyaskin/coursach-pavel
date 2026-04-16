// Types for API responses

export interface User {
  customer_id: number;
  full_name: string;
  email: string;
  phone?: string;
  registration_date: string;
}

export interface Product {
  product_id: number;
  sku: string;
  name: string;
  description: string;
  price: number;
  weight?: number;
  brand?: string;
  is_active: boolean;
  supplier_id?: number;
  category_id?: number;
  category_name?: string;
  image_url?: string;
  rating?: number;
  reviews_count?: number;
}

export interface Category {
  category_id: number;
  name: string;
  description?: string;
  parent_category_id?: number;
}

export interface CartItem {
  product_id: number;
  quantity: number;
  price: number;
  name: string;
}

export interface Order {
  order_id: number;
  order_number: string;
  order_date: string;
  order_status: 'pending' | 'confirmed' | 'processing' | 'shipping' | 'delivered' | 'cancelled';
  total_amount: number;
  notes?: string;
  items: OrderItem[];
  delivery_address?: string;
  tracking_number?: string;
}

export interface OrderItem {
  order_item_id: number;
  product_id: number;
  product_name: string;
  quantity: number;
  price_per_unit: number;
}

export interface Address {
  address_id: number;
  customer_id: number;
  country?: string;
  city: string;
  street: string;
  house: string;
  apartment?: string;
  postal_code?: string;
  address_type: 'delivery' | 'payment';
  is_default?: boolean;
}

export interface Review {
  review_id: number;
  product_id: number;
  customer_id: number;
  customer_name: string;
  rating: number;
  review_text?: string;
  review_date: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: 'Bearer';
}

export interface ApiError {
  detail: string;
  status_code?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}
