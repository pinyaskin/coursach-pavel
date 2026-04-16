// Addresses API
import { api } from '@/shared/api/client';
import type { Address } from '@/entities/types';

export interface CreateAddressRequest {
  city: string;
  street: string;
  house: string;
  apartment?: string;
  postal_code?: string;
  country?: string;
  address_type: 'delivery' | 'payment';
  is_default?: boolean;
}

export interface UpdateAddressRequest {
  city?: string;
  street?: string;
  house?: string;
  apartment?: string;
  postal_code?: string;
  country?: string;
  address_type?: 'delivery' | 'payment';
  is_default?: boolean;
}

export const addressesApi = {
  // Get user addresses
  getAddresses: async (): Promise<Address[]> => {
    const response = await api.get<Address[]>('/addresses');
    return response.data;
  },

  // Get single address
  getAddress: async (addressId: number): Promise<Address> => {
    const response = await api.get<Address>(`/addresses/${addressId}`);
    return response.data;
  },

  // Create address
  createAddress: async (data: CreateAddressRequest): Promise<Address> => {
    const response = await api.post<Address>('/addresses', data);
    return response.data;
  },

  // Update address
  updateAddress: async (addressId: number, data: UpdateAddressRequest): Promise<Address> => {
    const response = await api.patch<Address>(`/addresses/${addressId}`, data);
    return response.data;
  },

  // Delete address
  deleteAddress: async (addressId: number): Promise<void> => {
    await api.delete(`/addresses/${addressId}`);
  },

  // Set default address
  setDefault: async (addressId: number): Promise<Address[]> => {
    const response = await api.post<Address[]>(`/addresses/${addressId}/set-default`);
    return response.data;
  },
};
