// TanStack Query hooks factory
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as api from './endpoints';

// Query keys
export const queryKeys = {
  userProfile: ['userProfile'],
  userData: ['userData'],
  dashboardData: ['dashboardData'],
  feedingHistory: ['feedingHistory'],
};

// User hooks
export const useUserProfile = () =>
  useQuery({
    queryKey: queryKeys.userProfile,
    queryFn: api.getUserProfile,
  });

export const useUserData = () =>
  useQuery({
    queryKey: queryKeys.userData,
    queryFn: api.getUserData,
  });

export const useUpdateUserAccount = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: api.updateUserAccount,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.userProfile });
      queryClient.invalidateQueries({ queryKey: queryKeys.userData });
    },
  });
};

export const useUpdateUserSettings = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: api.updateUserSettings,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.userProfile });
      queryClient.invalidateQueries({ queryKey: queryKeys.userData });
    },
  });
};

export const useChangePassword = () =>
  useMutation({
    mutationFn: api.changePassword,
  });

// Dashboard hooks
export const useDashboardData = () =>
  useQuery({
    queryKey: queryKeys.dashboardData,
    queryFn: api.getDashboardData,
  });

export const useFeedPet = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: api.feedPet,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.dashboardData });
      queryClient.invalidateQueries({ queryKey: queryKeys.feedingHistory });
    },
  });
};

// History hooks
export const useFeedingHistory = () =>
  useQuery({
    queryKey: queryKeys.feedingHistory,
    queryFn: api.getFeedingHistory,
  });

export const useDeleteFeedingRecord = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: api.deleteFeedingRecord,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.feedingHistory });
    },
  });
};

// Auth hooks (no caching needed)
export const useLogin = () =>
  useMutation({
    mutationFn: api.loginUser,
  });

export const useRegister = () =>
  useMutation({
    mutationFn: api.registerUser,
  });

export const useFoodHistory = (params) =>
  useQuery({
    queryKey: ['foodHistory', params],
    queryFn: () => api.getFoodHistory(params),
    enabled: !!params.device_id,
  });

export const useWaterHistory = (params) =>
  useQuery({
    queryKey: ['waterHistory', params],
    queryFn: () => api.getWaterHistory(params),
    enabled: !!params.device_id,
  });
