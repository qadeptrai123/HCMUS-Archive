import React, { createContext, useContext, useState } from 'react';
import { apiClient } from './api/client';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);

  const login = async ({ email, password }) => {
    try {
      
      // Store tokens and secret code
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      console.log(data.secret_code)
      localStorage.setItem('secret_code', data.secret_code);
      
      
      setUser(data);
      return data;
    } catch (err) {
      setUser(null);
      throw err;
    }
  };

  const register = async (data) => {
    try {
      
      // Store tokens and secret code
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      console.log(data.secret_code)
      localStorage.setItem('secret_code', data.secret_code);
      
      setUser(data);
      return data;
    } catch (err) {
      setUser(null);
      throw err;
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('secret_code');
  };

  const refreshUserToken = async () => {
    try {
      await apiClient('/auth/refresh', {
        method: 'POST',
      });
      return true;
    } catch (error) {
      console.error('Failed to refresh token:', error);
      logout();
      return false;
    }
  };

  const isAuthenticated = !!localStorage.getItem('token');

  return (
    <AuthContext.Provider value={{ 
      user, 
      login, 
      register, 
      logout, 
      refreshUserToken,
      isAuthenticated 
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
