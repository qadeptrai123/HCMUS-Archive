// utils/errorHandler.js
// Centralized error handling for API requests

export const handleApiError = (error) => {
  if (error.message.includes('Authentication failed')) {
    // Token refresh failed, user will be redirected to login
    return 'Your session has expired. Please log in again.';
  }
  
  if (error.message.includes('Network request failed') || error.message.includes('fetch')) {
    return 'Network error. Please check your internet connection and try again.';
  }
  
  if (error.message.includes('MQTT')) {
    return 'Device communication error. Please ensure your device is connected.';
  }
  
  // Return the original error message or a generic one
  return error.message || 'An unexpected error occurred. Please try again.';
};

export const isNetworkError = (error) => {
  return error.message.includes('Network request failed') || 
         error.message.includes('fetch') ||
         error.name === 'TypeError';
};

export const isAuthError = (error) => {
  return error.message.includes('Authentication failed') ||
         error.message.includes('Invalid token') ||
         error.message.includes('Unauthorized');
};
