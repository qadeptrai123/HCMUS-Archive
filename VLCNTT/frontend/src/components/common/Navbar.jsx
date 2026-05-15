import React from 'react';
import Hamburger from '../../assets/hamburger.jsx';
import MQTTStatus from '../common/MQTTStatus.jsx';

const Navbar = ({ onMenuClick, userData, loading, error }) => {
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
    <nav className="w-full h-13 flex items-center justify-between px-3 bg-[#D9C47A]">
      <button
        className="bg-[#16AD34] rounded w-10 h-10 mr-2 my-auto"
        onClick={onMenuClick}
        aria-label="Open menu"
      >
        <Hamburger/>
      </button>
      
      {/* MQTT Status */}
      <MQTTStatus />
      
      {/* User Info Section */}
      
    </nav>
  );
};

export default Navbar;
