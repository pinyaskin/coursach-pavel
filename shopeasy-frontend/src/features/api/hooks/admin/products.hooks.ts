// Admin Products hooks
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { adminProductsApi, type ProductFormData } from '../../admin/products.api';

export const useAdminProducts = (page: number = 1, pageSize: number = 20) => {
  return useQuery({
    queryKey: ['admin-products', page, pageSize],
    queryFn: () => adminProductsApi.getProducts(page, pageSize),
  });
};

export const useAdminProduct = (id: number) => {
  return useQuery({
    queryKey: ['admin-product', id],
    queryFn: () => adminProductsApi.getProduct(id),
    enabled: !!id,
  });
};

export const useCreateProduct = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: ProductFormData) => adminProductsApi.createProduct(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-products'] });
    },
  });
};

export const useUpdateProduct = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<ProductFormData> }) =>
      adminProductsApi.updateProduct(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-products'] });
      queryClient.invalidateQueries({ queryKey: ['admin-product'] });
    },
  });
};

export const useDeleteProduct = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (id: number) => adminProductsApi.deleteProduct(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['admin-products'] });
    },
  });
};
