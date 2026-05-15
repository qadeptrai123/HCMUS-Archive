import React, { useState, useEffect } from 'react';
import { useAuth } from '../Auth';
import { useNavigate } from 'react-router-dom';
import { useNotification } from '../contexts/NotificationContext';
import EditModal from '../components/common/EditModal';
import PasswordModal from '../components/common/PasswordModal';
import { 
  useUserProfile,
  useUpdateUserAccount, 
  useUpdateUserSettings,
  useChangePassword, 
  useUserData
} from '../api/hooks';


// Entry component for displaying and editing fields
const Entry = ({ label, value, onEdit, last, editable = false, loading = false, showValue = true }) => (
  <div className={`flex items-center justify-between py-2 border-gray-300 ${last ? '' : 'border-b'}`}>
    <span className="text-gray-700">{label}</span>
    <div className="flex items-center gap-2 text-gray-500">
      {loading ? (
        <span>Loading...</span>
      ) : (
        <>
          {showValue && <span className="text-sm">{value}</span>}
          {editable && (
            <button 
              onClick={onEdit}
              className="px-3 py-1 rounded bg-green-100 text-green-700 text-sm font-semibold hover:bg-green-200"
            >
              Edit
            </button>
          )}
        </>
      )}
    </div>
  </div>
);

// UserAccountCard component
const UserAccountCard = ({ user, onEdit, onChangePassword }) => (
  <div className="bg-white rounded-xl shadow p-4 mb-4">
    <h3 className="font-bold text-lg mb-3 text-black">User account</h3>
    <Entry 
      label="Name" 
      value={user.display_name || 'Not set'} 
      onEdit={() => onEdit('display_name')} 
      editable 
    />
    <Entry label="Email" value={user.email} showValue={true} />
    <Entry 
      label="Password" 
      value=""
      showValue={false}
      onEdit={onChangePassword}
      editable
      last={true} 
    />
  </div>
);

// SystemSettingCard component - simplified
const SystemSettingCard = ({ settings, onEdit }) => (
  <div className="bg-white rounded-xl shadow p-4 mb-4">
    <h3 className="font-bold text-lg mb-3">System setting</h3>
    <Entry 
      label="Default Portion" 
      value={`${settings.default_portion || 30} seconds`} 
      onEdit={() => onEdit('default_portion')} 
      editable 
      last={true} 
    />
  </div>
);

const Settings = () => {
  const { logout } = useAuth();
  const { showSuccess, showError, showWarning } = useNotification();
  
  // TanStack Query hooks
  const { data: user, isLoading, error: queryError } = useUserData();
  const updateUserAccountMutation = useUpdateUserAccount();
  const updateUserSettingsMutation = useUpdateUserSettings();
  const changePasswordMutation = useChangePassword();

  const [editModal, setEditModal] = useState({
    isOpen: false,
    field: '',
    currentValue: ''
  });
  const [passwordModal, setPasswordModal] = useState(false);
  const navigate = useNavigate();
  const handleEdit = (field) => {
    setEditModal({
      isOpen: true,
      field,
      currentValue: user[field] || ''
    });
  };

  const handleSave = async (field, value) => {
    const fieldName = field === 'default_portion' ? 'Default Portion' : 'Display Name';
    
    // Determine which mutation to use
    const isSystemSetting = field === 'default_portion';
    const mutation = isSystemSetting ? updateUserSettingsMutation : updateUserAccountMutation;
    
    try {
      const updateData = field === 'default_portion' 
        ? { [field]: parseInt(value) || 30 }
        : { [field]: value };
        
      await mutation.mutateAsync(updateData);
      
      showSuccess(
        `${fieldName} updated successfully`,
        'Changes saved to your account'
      );
      setEditModal({ isOpen: false, field: '', currentValue: '' });
    } catch (error) {
      console.error(`Error updating ${field}:`, error);
      showError(
        `Failed to update ${fieldName}`,
        'Please try again'
      );
    }
  };

  const handlePasswordChange = async (passwordData) => {
    try {
      await changePasswordMutation.mutateAsync(passwordData);
      showSuccess(
        'Password changed successfully',
        'Your account is now more secure'
      );
      setPasswordModal(false);
    } catch (error) {
      console.error('Error changing password:', error);
      showError(
        'Failed to change password',
        error.response?.data?.detail || 'Please try again'
      );
    }
  };

  const handleChangePassword = () => {
    setPasswordModal(true);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#F3F4F6] pb-4">
        <div className="max-w-md mx-auto pt-4 px-2">
          <h1 className="text-2xl font-bold text-black mb-1">Settings</h1>
          <p className="text-gray-500 mb-4">Manage account and system settings</p>
          <div className="bg-white rounded-xl shadow p-4 mb-4">
            <div className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-4 bg-gray-200 rounded"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F3F4F6] pb-4">
      <div className="max-w-md mx-auto pt-4 px-2">
        <div className="flex items-center justify-between mb-1">
          <h1 className="text-2xl font-bold text-black">Settings</h1>
        </div>
        <p className="text-gray-500 mb-4">Manage account and system settings</p>
        
        {queryError && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            Failed to load user profile
          </div>
        )}

        {user && (
          <>
            <UserAccountCard user={user} onEdit={handleEdit} onChangePassword={handleChangePassword} />
            {/* <SystemSettingCard 
              settings={{ default_portion: user.default_portion }} 
              onEdit={handleEdit} 
            /> */}
          </>
        )}

        <button 
          onClick={handleLogout}
          className="w-full py-3 rounded-xl font-bold bg-[#F44336] text-white text-lg mt-2 hover:bg-red-600"
        >
          Logout
        </button>

        <EditModal
          isOpen={editModal.isOpen}
          onClose={() => setEditModal({ isOpen: false, field: '', currentValue: '' })}
          field={editModal.field}
          currentValue={editModal.currentValue}
          onSave={handleSave}
          loading={updateUserAccountMutation.isPending || updateUserSettingsMutation.isPending}
        />

        <PasswordModal
          isOpen={passwordModal}
          onClose={() => setPasswordModal(false)}
          onSave={handlePasswordChange}
          loading={changePasswordMutation.isPending}
        />
      </div>
    </div>
  );
};

export default Settings;
