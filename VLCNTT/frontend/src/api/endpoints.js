// Raw API endpoint functions
import { apiClient } from './client';

// Auth endpoints
export const loginUser = (credentials) =>
  apiClient('/auth/login', {
    method: 'POST',
    body: credentials,
  });

export const registerUser = (userData) =>
  apiClient('/auth/register', {
    method: 'POST',
    body: userData,
  });

export const refreshToken = () =>
  apiClient('/auth/refresh', {
    method: 'POST',
  });

// User endpoints
export const getUserProfile = () =>
  apiClient('/auth/user-profile');

export const getUserData = () =>
  apiClient('/auth/user-data');

export const updateUserAccount = (data) =>
  apiClient('/settings/update-account', {
    method: 'PUT',
    body: data,
  });

export const updateUserSettings = (data) =>
  apiClient('/settings/update-settings', {
    method: 'PUT',
    body: data,
  });

export const changePassword = (data) =>
  apiClient('/settings/change-password', {
    method: 'PUT',
    body: data,
  });

// Dashboard endpoints
export const getDashboardData = () =>
  apiClient('/dashboard/data');

export const feedPet = (data) =>
  apiClient('/dashboard/feed', {
    method: 'POST',
    body: data,
  });

// History endpoints
export const getFeedingHistory = () =>
  apiClient('/history/feeding');

export const deleteFeedingRecord = (id) =>
  apiClient(`/history/feeding/${id}`, {
    method: 'DELETE',
  });

export const getFoodHistory = (params) =>
  apiClient(`/statistics/food-history?device_id=pet-feeder&year=${params.year}&month=${params.month}`);

export const getWaterHistory = (params) =>
  apiClient(`/statistics/water-history?device_id=pet-feeder&year=${params.year}&month=${params.month}`);
