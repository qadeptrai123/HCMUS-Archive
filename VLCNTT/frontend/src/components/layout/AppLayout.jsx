import React from 'react';
import { useState } from 'react';
import Navbar from '../common/Navbar';
import Sidebar from '../common/Sidebar';
import { AuthProvider } from '../../Auth.jsx';
import { useTokenRefresh } from '../../hooks/useTokenRefresh.js';
import { useUserData } from '../../api/hooks';

const AppLayoutContent = ({ children }) => {
  const [menuOpen, setMenuOpen] = useState(false);
  
  // Initialize automatic token refresh
  useTokenRefresh();
  
  // Fetch user data once at the layout level
  const { data: userData, isLoading: loading, error } = useUserData();

  return (
    <div className="min-h-screen w-full bg-[#F3F4F6]">
      <Navbar 
        onMenuClick={() => setMenuOpen(!menuOpen)} 
        userData={userData}
        loading={loading}
        error={error}
      />
      {/* Sidebar and overlay */}
      {menuOpen && (
        <Sidebar 
          onClose={() => setMenuOpen(false)}
        />
      )}
      <main className="max-w-md mx-auto pt-0 pb-4 px-4">
        {children}
      </main>
    </div>
  );
};

const AppLayout = ({ children }) => {
  return (
    <AuthProvider>
      <AppLayoutContent>
        {children}
      </AppLayoutContent>
    </AuthProvider>
  );
};

export default AppLayout;
