// Products hooks
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { productsApi, type ProductsFilters } from '@/features/api/products.api';

export const useProducts = (filters?: ProductsFilters) => {
  return useQuery({
    queryKey: ['products', filters],
    queryFn: () => productsApi.getProducts(filters),
  });
};

export const useProduct = (id: number) => {
  return useQuery({
    queryKey: ['product', id],
    queryFn: () => productsApi.getProduct(id),
    enabled: !!id,
  });
};

export const useCategories = () => {
  return useQuery({
    queryKey: ['categories'],
    queryFn: () => productsApi.getCategories(),
  });
};

export const usePopularProducts = (limit: number = 8) => {
  return useQuery({
    queryKey: ['popular-products', limit],
    queryFn: () => productsApi.getPopularProducts(limit),
  });
};

export const useSearchProducts = (query: string) => {
  return useQuery({
    queryKey: ['search-products', query],
    queryFn: () => productsApi.searchProducts(query),
    enabled: query.length > 0,
  });
};
