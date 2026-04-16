// Addresses hooks
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { addressesApi, type CreateAddressRequest, type UpdateAddressRequest } from '@/features/api/addresses.api';

export const useAddresses = () => {
  return useQuery({
    queryKey: ['addresses'],
    queryFn: () => addressesApi.getAddresses(),
  });
};

export const useAddress = (addressId: number) => {
  return useQuery({
    queryKey: ['address', addressId],
    queryFn: () => addressesApi.getAddress(addressId),
    enabled: !!addressId,
  });
};

export const useCreateAddress = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: CreateAddressRequest) => addressesApi.createAddress(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['addresses'] });
    },
  });
};

export const useUpdateAddress = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ addressId, data }: { addressId: number; data: UpdateAddressRequest }) =>
      addressesApi.updateAddress(addressId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['addresses'] });
    },
  });
};

export const useDeleteAddress = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (addressId: number) => addressesApi.deleteAddress(addressId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['addresses'] });
    },
  });
};

export const useSetDefaultAddress = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (addressId: number) => addressesApi.setDefault(addressId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['addresses'] });
    },
  });
};
