import { useEffect, useCallback } from 'react';
import { useAuth } from '../Auth';
import { apiClient } from '../api/client';

export const useTokenRefresh = () => {
  const { logout } = useAuth();

  const handleTokenRefresh = useCallback(async () => {
    try {
      await apiClient('/auth/refresh', {
        method: 'POST',
      });
      console.log('Token refreshed successfully');
    } catch (error) {
      console.error('Failed to refresh token:', error);
      logout();
    }
  }, [logout]);

  const setupTokenRefreshTimer = useCallback(() => {
    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      // Decode JWT to get expiration time
      const payload = JSON.parse(atob(token.split('.')[1]));
      const currentTime = Math.floor(Date.now() / 1000);
      const expirationTime = payload.exp;
      
      if (!expirationTime) return;

      // Refresh token 5 minutes before expiration
      const refreshTime = (expirationTime - currentTime - 300) * 1000;
      
      if (refreshTime > 0) {
        console.log(`Token will be refreshed in ${Math.floor(refreshTime / 1000 / 60)} minutes`);
        
        const timeoutId = setTimeout(() => {
          handleTokenRefresh();
        }, refreshTime);

        return timeoutId;
      } else {
        // Token is already expired or about to expire, refresh immediately
        handleTokenRefresh();
      }
    } catch (error) {
      console.error('Error parsing token:', error);
    }
  }, [handleTokenRefresh]);

  useEffect(() => {
    let timeoutId;

    const startTokenRefreshTimer = () => {
      timeoutId = setupTokenRefreshTimer();
    };

    // Start timer on mount
    startTokenRefreshTimer();

    // Listen for token changes in localStorage
    const handleStorageChange = (e) => {
      if (e.key === 'token') {
        if (timeoutId) {
          clearTimeout(timeoutId);
        }
        if (e.newValue) {
          startTokenRefreshTimer();
        }
      }
    };

    window.addEventListener('storage', handleStorageChange);

    // Cleanup
    return () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
      window.removeEventListener('storage', handleStorageChange);
    };
  }, [setupTokenRefreshTimer]);

  return {
    refreshToken: handleTokenRefresh
  };
};
