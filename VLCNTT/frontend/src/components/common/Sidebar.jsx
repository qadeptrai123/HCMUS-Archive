import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../Auth';
import { useUserData } from '../../api/hooks';
import '../../styles/sidebar.css';

const Sidebar = ({ onClose }) => {
  const [closing, setClosing] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { logout } = useAuth();
  
  // Get user data using TanStack Query
  const { data: userData, isLoading: loading, error } = useUserData();

  const handleClose = () => {
    setClosing(true);
    setTimeout(() => {
      setClosing(false);
      onClose();
    }, 300);
  };

  const handleNavigation = (path) => {
    navigate(path);
    handleClose(); // Close sidebar after navigation
  };

  const isActivePage = (path) => {
    return location.pathname === path;
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
    handleClose();
  };

  const getDisplayName = () => {
    if (loading) return 'Loading...';
    if (error) return 'User';
    if (userData?.display_name) return userData.display_name;
    if (userData?.email) {
      // Extract name from email if no display name
      return userData.email.split('@')[0];
    }
    return 'User';
  };

  const getInitials = () => {
    if (loading || error) return 'U';
    if (userData?.display_name) {
      const names = userData.display_name.split(' ');
      if (names.length >= 2) {
        return (names[0][0] + names[1][0]).toUpperCase();
      }
      return userData.display_name[0]?.toUpperCase() || 'U';
    }
    if (userData?.email) {
      return userData.email[0].toUpperCase();
    }
    return 'U';
  };

  return (
    <>
      <div
        className={`sidebar-overlay${closing ? ' sidebar-overlay-exit' : ''}`}
        onClick={handleClose}
      />
      <div className={`sidebar-panel${closing ? ' sidebar-panel-exit' : ''}`}>
        <div className="flex items-center gap-3 mb-6">
          {/* User Avatar */}
          <div className="w-12 h-12 bg-[#16AD34] rounded-full flex items-center justify-center">
            <span className="text-white text-lg font-bold">
              {getInitials()}
            </span>
          </div>
          <div>
            <div className="font-semibold">{getDisplayName()}</div>
            <div className="text-sm text-gray-500">Pet owner</div>
            {userData?.email && (
              <div className="text-xs text-gray-400 truncate max-w-[150px]">
                {userData.email}
              </div>
            )}
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <button 
            onClick={() => handleNavigation('/dashboard')}
            className={`flex items-center gap-2 rounded-lg px-4 py-2 font-semibold transition-colors ${
              isActivePage('/dashboard') 
                ? 'bg-[#22C55E] text-white' 
                : 'text-black hover:bg-gray-100'
            }`}
          >
            <svg width="20" height="20" fill="none" viewBox="0 0 24 24">
              <path 
                d="M3 9.75V19a2 2 0 002 2h14a2 2 0 002-2V9.75" 
                stroke={isActivePage('/dashboard') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <path 
                d="M12 3v12" 
                stroke={isActivePage('/dashboard') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <path 
                d="M7.5 7.5L12 3l4.5 4.5" 
                stroke={isActivePage('/dashboard') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
            Dashboard
            {isActivePage('/dashboard') && <span className="ml-auto">→</span>}
          </button>
          
          {/* <button 
            onClick={() => handleNavigation('/history')}
            className={`flex items-center gap-2 rounded-lg px-4 py-2 font-semibold transition-colors ${
              isActivePage('/history') 
                ? 'bg-[#22C55E] text-white' 
                : 'text-black hover:bg-gray-100'
            }`}
          >
            <svg width="20" height="20" fill="none" viewBox="0 0 24 24">
              <rect 
                x="3" 
                y="4" 
                width="18" 
                height="18" 
                rx="2" 
                stroke={isActivePage('/history') ? '#fff' : '#000'} 
                strokeWidth="2"
              />
              <path 
                d="M8 2v4" 
                stroke={isActivePage('/history') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round"
              />
              <path 
                d="M16 2v4" 
                stroke={isActivePage('/history') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round"
              />
            </svg>
            History
            {isActivePage('/history') && <span className="ml-auto">→</span>}
          </button> */}
          
          <button 
            onClick={() => handleNavigation('/statistics')}
            className={`flex items-center gap-2 rounded-lg px-4 py-2 font-semibold transition-colors ${
              isActivePage('/statistics') 
                ? 'bg-[#22C55E] text-white' 
                : 'text-black hover:bg-gray-100'
            }`}
          >
            <svg width="20" height="20" fill="none" viewBox="0 0 24 24">
              <path 
                d="M4 17V7a2 2 0 012-2h12a2 2 0 012 2v10" 
                stroke={isActivePage('/statistics') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <path 
                d="M12 12v5" 
                stroke={isActivePage('/statistics') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round"
              />
              <path 
                d="M8 12v5" 
                stroke={isActivePage('/statistics') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round"
              />
              <path 
                d="M16 12v5" 
                stroke={isActivePage('/statistics') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round"
              />
            </svg>
            Statistics
            {isActivePage('/statistics') && <span className="ml-auto">→</span>}
          </button>
          
          <button 
            onClick={() => handleNavigation('/settings')}
            className={`flex items-center gap-2 rounded-lg px-4 py-2 font-semibold transition-colors ${
              isActivePage('/settings') 
                ? 'bg-[#22C55E] text-white' 
                : 'text-black hover:bg-gray-100'
            }`}
          >
            <svg width="20" height="20" fill="none" viewBox="0 0 24 24">
              <circle 
                cx="12" 
                cy="12" 
                r="3" 
                stroke={isActivePage('/settings') ? '#fff' : '#000'} 
                strokeWidth="2"
              />
              <path 
                d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 01-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09a1.65 1.65 0 00-1-1.51 1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09a1.65 1.65 0 001.51-1 1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06a1.65 1.65 0 001.82.33h.09a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51h.09a1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06a1.65 1.65 0 00-.33 1.82v.09a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" 
                stroke={isActivePage('/settings') ? '#fff' : '#000'} 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
            Settings
            {isActivePage('/settings') && <span className="ml-auto">→</span>}
          </button>
          
          {/* Divider */}
          <div className="border-t border-gray-200 my-3"></div>
          
          {/* Logout Button */}
          <button 
            onClick={handleLogout}
            className="flex items-center gap-2 rounded-lg px-4 py-2 font-semibold text-red-600 hover:bg-red-50 transition-colors"
          >
            <svg width="20" height="20" fill="none" viewBox="0 0 24 24">
              <path 
                d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4" 
                stroke="#dc2626" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <polyline 
                points="16 17 21 12 16 7" 
                stroke="#dc2626" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <line 
                x1="21" 
                y1="12" 
                x2="9" 
                y2="12" 
                stroke="#dc2626" 
                strokeWidth="2" 
                strokeLinecap="round"
              />
            </svg>
            Logout
          </button>
        </div>
      </div>
    </>
  );
};

export default Sidebar;
