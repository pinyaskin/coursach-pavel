// Users hooks
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { usersApi, type UpdateProfileRequest, type ChangePasswordRequest } from '@/features/api/users.api';

export const useProfile = () => {
  return useQuery({
    queryKey: ['profile'],
    queryFn: () => usersApi.getProfile(),
  });
};

export const useUpdateProfile = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: UpdateProfileRequest) => usersApi.updateProfile(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] });
      queryClient.invalidateQueries({ queryKey: ['user'] });
    },
  });
};

export const useChangePassword = () => {
  return useMutation({
    mutationFn: (data: ChangePasswordRequest) => usersApi.changePassword(data),
  });
};
